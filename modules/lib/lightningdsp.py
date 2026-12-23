"""Reconcile LightningDSP / JamesDSP SharedPreferences and Presets over adb + root."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import shlex
import sys
import tarfile
import tempfile
import xml.etree.ElementTree as ET

import deploy  # ../keyboard/deploy.py
import prefs  # ./prefs.py


FLOAT_KEYS = frozenset({
    "output_postgain",
    "limiter_threshold",
    "limiter_release",
    "compander_timeconstant",
    "bass_max_gain",
    "tube_drive",
    "stereowide_mode",
    "audioformat_buffersize",
})


def normalize_store(values):
    """Coerce known float DSP keys to explicit float values."""
    out = {}
    for key, value in values.items():
        if key in FLOAT_KEYS and isinstance(value, (int, float)) and not isinstance(value, bool):
            out[key] = {"type": "float", "value": float(value)}
        else:
            out[key] = value
    return out


def validate_manifest(manifest):
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be a JSON object")
    package = manifest.get("package")
    if not isinstance(package, str) or not package:
        raise ValueError("manifest.package must be a non-empty string")
    settings = manifest.get("settings", {})
    if not isinstance(settings, dict):
        raise ValueError("manifest.settings must be an object")
    dsp = manifest.get("dsp", {})
    if not isinstance(dsp, dict):
        raise ValueError("manifest.dsp must be an object")
    presets = manifest.get("presets", {})
    if not isinstance(presets, dict):
        raise ValueError("manifest.presets must be an object")
    for name, stores in presets.items():
        if not name or "/" in name or name in (".", ".."):
            raise ValueError(f"invalid preset name: {name!r}")
        if not isinstance(stores, dict):
            raise ValueError(f"preset {name!r} must be an object of store -> prefs")
        for store_name, store_vals in stores.items():
            if not isinstance(store_vals, dict):
                raise ValueError(f"preset {name!r} store {store_name!r} must be an object")
    active = manifest.get("activePreset")
    if active is not None and active not in presets:
        raise ValueError(f"activePreset {active!r} not found in manifest.presets")


def effective_dsp_stores(manifest):
    stores = {}
    active = manifest.get("activePreset")
    if active is not None:
        for store_name, values in manifest["presets"][active].items():
            stores[store_name] = dict(values)
    for store_name, values in manifest.get("dsp", {}).items():
        merged = dict(stores.get(store_name, {}))
        merged.update(values)
        stores[store_name] = merged
    return stores


def preset_metadata(package):
    if "rootless" in package:
        flavor = "rootlessFdroid"
        app_version = "1.6.14"
    else:
        flavor = "rootFullRelease"
        app_version = "1.7.7"
    return (
        "version=3\n"
        f"app_version={app_version}\n"
        f"app_flavor={flavor}\n"
        "liveprog_included=true\n"
        "min_version_code=26\n"
    ).encode("utf-8")


def build_preset_tar(package, stores):
    """Build a deterministic LightningDSP/JamesDSP preset .tar archive."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as tf:
        for store_name in sorted(stores):
            _, root = prefs.merge(ET.Element("map"), normalize_store(stores[store_name]))
            payload = prefs.serialize(root)
            info = tarfile.TarInfo(name=f"{store_name}.xml")
            info.size = len(payload)
            info.mode = 0o600
            info.mtime = 0
            info.uid = 0
            info.gid = 0
            info.uname = "root"
            info.gname = "root"
            tf.addfile(info, io.BytesIO(payload))
        meta = preset_metadata(package)
        info = tarfile.TarInfo(name="metadata")
        info.size = len(meta)
        info.mode = 0o600
        info.mtime = 0
        info.uid = 0
        info.gid = 0
        info.uname = "root"
        info.gname = "root"
        tf.addfile(info, io.BytesIO(meta))
    return buf.getvalue()


def device_sha256(device, path):
    if not prefs.exists(device, path):
        return None
    out = deploy.root_shell(device, "sha256sum", path).strip()
    return out.split()[0] if out else None


def list_device_presets(device, presets_dir):
    if not prefs.exists(device, presets_dir):
        return []
    out = deploy.root_shell(
        device,
        "sh",
        "-c",
        f"ls -1 {shlex.quote(presets_dir)} 2>/dev/null || true",
    )
    return sorted(line.strip() for line in out.splitlines() if line.strip().endswith(".tar"))


def push_external_file(device, path, data):
    with tempfile.NamedTemporaryFile("wb", delete=False) as local:
        local.write(data)
        staged = Path(local.name)
    directory = None
    try:
        directory = device.shell("mktemp", "-d", "/data/local/tmp/android-ext.XXXXXXXX")
        device.adb("push", str(staged), directory + "/file")
        parent = str(Path(path).parent)
        deploy.root_shell(device, "mkdir", "-p", parent)
        deploy.root_shell(device, "cp", directory + "/file", path)
        deploy.root_shell(device, "chmod", "660", path)
    finally:
        staged.unlink()
        if directory is not None:
            device.shell("rm", "-rf", directory)


def reconcile(device, manifest, apply_changes):
    package = manifest["package"]
    prefs.require_package(device, package)
    uid = prefs.app_uid(device, package)
    prefs_dir = f"/data/data/{package}/shared_prefs"
    presets_dir = f"/storage/emulated/0/Android/data/{package}/files/Presets"

    xml_targets = {}
    if manifest.get("settings"):
        xml_targets["application"] = normalize_store(manifest["settings"])
    for store_name, values in effective_dsp_stores(manifest).items():
        xml_targets[store_name] = normalize_store(values)

    xml_changes = []
    for store_name, wanted in sorted(xml_targets.items()):
        path = f"{prefs_dir}/{store_name}.xml"
        current_root = prefs.read(device, path)
        changed, new_root = prefs.merge(current_root, wanted)
        if changed:
            xml_changes.append((store_name, path, changed, prefs.serialize(new_root)))

    preset_changes = []
    declared_tar_names = set()
    for name, stores in sorted(manifest.get("presets", {}).items()):
        tar_name = f"{name}.tar"
        declared_tar_names.add(tar_name)
        tar_bytes = build_preset_tar(package, stores)
        want_sha = hashlib.sha256(tar_bytes).hexdigest()
        dest = f"{presets_dir}/{tar_name}"
        have_sha = device_sha256(device, dest)
        if have_sha != want_sha:
            preset_changes.append((name, dest, tar_bytes))

    prune_files = []
    if manifest.get("prunePresets"):
        for existing in list_device_presets(device, presets_dir):
            if existing not in declared_tar_names:
                prune_files.append(f"{presets_dir}/{existing}")

    if not xml_changes and not preset_changes and not prune_files:
        print(f"LightningDSP ({package}): match")
        return 0

    for store_name, _, changed, _ in xml_changes:
        print(f"LightningDSP ({package}) {store_name}.xml: set {', '.join(changed)}")
    for name, _, _ in preset_changes:
        print(f"LightningDSP ({package}) preset: write {name}.tar")
    for path in prune_files:
        print(f"LightningDSP ({package}) preset: remove {Path(path).name}")

    if not apply_changes:
        return 2

    deploy.root_shell(device, "am", "force-stop", "--user", "0", package)
    for _, path, _, data in xml_changes:
        prefs.push(device, path, data, uid)
    for _, dest, tar_bytes in preset_changes:
        push_external_file(device, dest, tar_bytes)
    for path in prune_files:
        deploy.root_shell(device, "rm", "-f", path)
    return 0


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Reconcile LightningDSP / JamesDSP settings and presets.")
    parser.add_argument("--manifest", required=True, help="Path to JSON manifest.")
    parser.add_argument("--identity", action="append", default=[], help="Expected getprop key=value.")
    parser.add_argument("--serial", help="ADB device serial.")
    parser.add_argument("--check-manifest", action="store_true", help="Validate manifest and exit.")
    parser.add_argument("action", nargs="?", choices=["plan", "apply"], help="Reconciler action.")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    validate_manifest(manifest)
    if args.check_manifest:
        return 0
    if not args.action:
        raise SystemExit("action (plan or apply) is required")
    identity = dict(item.split("=", 1) for item in args.identity)
    device = deploy.AdbDevice(args.serial)
    prefs.verify_identity(device, identity)
    deploy.require_root(device)
    return reconcile(device, manifest, apply_changes=(args.action == "apply"))


if __name__ == "__main__":
    raise SystemExit(main())
