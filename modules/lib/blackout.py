"""Reconcile BlackOut (com.umutk.blackout) SharedPreferences over adb + root.

Merges declared keys into `/data/data/<package>/shared_prefs/<file>` while
preserving undeclared keys (such as backup_uri). After apply, launches BlackOut
so its `SettingsMirror` pushes the updated preferences to LSPosed remote prefs.
"""

import argparse
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import deploy
import prefs

KNOWN_PREFER = {"root", "shizuku", "adb"}
KNOWN_BOOLEANS = {
    "lsp_on",
    "web_black",
    "amo_soft",
    "hook_test",
    "fdsys_on",
    "ly_on",
    "ly_protect",
    "pg_on",
    "pg_hue",
    "glob_pure",
    "sysdark_on",
    "inv_on",
}
KNOWN_FLOATS = {
    "limit",
    "keep",
    "ly_alpha",
    "crush_level",
    "dim_level",
    "pg_r",
    "pg_g",
    "pg_b",
    "pg_text",
    "pg_strength",
}
KNOWN_INTS = {"tint", "ly_color"}
KNOWN_SETS = {
    "lsp_off",
    "fd_apps",
    "smart_apps",
    "pgmod_apps",
    "ly_apps",
    "crush_apps",
    "inv_apps",
    "pages_apps",
    "editor_apps",
}


def prefs_path(manifest):
    return f"/data/data/{manifest['package']}/shared_prefs/{manifest['file']}"


def check_manifest(manifest):
    if set(manifest) != {"package", "file", "settings"}:
        raise ValueError("manifest must have package, file, settings")
    if not isinstance(manifest["package"], str) or not manifest["package"]:
        raise ValueError("package must be a non-empty string")
    if not isinstance(manifest["file"], str) or not manifest["file"].endswith(".xml"):
        raise ValueError("file must be an .xml filename")
    settings = manifest["settings"]
    if not isinstance(settings, dict):
        raise ValueError("settings must be a mapping")
    for key, value in settings.items():
        if value is None:
            continue
        if key == "prefer":
            if value not in KNOWN_PREFER:
                raise ValueError(f"prefer must be one of {sorted(KNOWN_PREFER)}")
        elif key in KNOWN_BOOLEANS:
            if not isinstance(value, bool):
                raise ValueError(f"{key} must be a bool")
        elif key in KNOWN_INTS:
            if type(value) is not int:
                raise ValueError(f"{key} must be an int")
        elif key in KNOWN_FLOATS:
            raw = value["value"] if isinstance(value, dict) and value.get("type") == "float" else value
            if isinstance(raw, bool) or not isinstance(raw, (int, float)):
                raise ValueError(f"{key} must be a number")
        elif key in KNOWN_SETS or key.startswith("pgview_"):
            if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
                raise ValueError(f"{key} must be a list of strings")
        elif key.startswith("ovno_"):
            if not isinstance(value, bool):
                raise ValueError(f"{key} must be a bool")
        elif key.startswith(("rc_", "ov_")):
            if not isinstance(value, str):
                raise ValueError(f"{key} must be a string")
        prefs.element(key, value)


def normalize_sets(settings):
    """Deduplicate and sort string sets for deterministic XML diffs."""
    out = {}
    for key, value in settings.items():
        if isinstance(value, list):
            out[key] = sorted(set(value))
        else:
            out[key] = value
    return out


def same_ignoring_set_order(root, values):
    """Compare SharedPreferences XML treating <set> membership as order-insensitive."""
    existing = {node.get("name"): node for node in root if node.get("name") is not None}
    changed = []
    for key, value in values.items():
        current = existing.get(key)
        if value is None:
            if current is not None:
                changed.append(key)
            continue
        if isinstance(value, list):
            if current is None or current.tag != "set" or set(prefs.strings_of(current)) != set(value):
                changed.append(key)
            continue
        if (
            current is not None
            and isinstance(value, (int, float))
            and not isinstance(value, bool)
            and current.tag in ("int", "long", "float")
        ):
            node = prefs.element(key, {"type": current.tag, "value": value})
        else:
            node = prefs.element(key, value)
        if not prefs.same(current, node):
            changed.append(key)
    return changed


def decode_xml(root):
    result = {}
    for node in root:
        name = node.get("name")
        if name is None:
            continue
        if node.tag == "boolean":
            result[name] = node.get("value") == "true"
        elif node.tag in ("int", "long"):
            result[name] = int(node.get("value"))
        elif node.tag == "float":
            result[name] = float(node.get("value"))
        elif node.tag == "string":
            result[name] = node.text or ""
        elif node.tag == "set":
            result[name] = sorted(prefs.strings_of(node))
    return result


def reconcile(device, manifest, apply):
    package = manifest["package"]
    prefs.require_package(device, package)
    path = prefs_path(manifest)
    current = prefs.read(device, path)
    values = normalize_sets(manifest["settings"])
    changed = same_ignoring_set_order(current, values)
    if not changed:
        print(f"BlackOut ({package}): match")
        return 0
    print(f"BlackOut ({package}): set {', '.join(changed)}")
    if not apply:
        return 3
    deploy.root_shell(device, "am", "force-stop", "--user", "0", package)
    current = prefs.read(device, path)
    _, merged = prefs.merge(current, values)
    prefs.push(device, path, prefs.serialize(merged), prefs.app_uid(device, package))
    # Launch BlackOut once so SettingsMirror pushes local prefs into LSPosed remote prefs.
    deploy.root_shell(device, "monkey", "-p", package, "-c", "android.intent.category.LAUNCHER", "1")
    return 0


def dump(device, manifest):
    package = manifest["package"]
    prefs.require_package(device, package)
    current = prefs.read(device, prefs_path(manifest))
    print(json.dumps(decode_xml(current), indent=2, sort_keys=True))
    return 0


def parse_identity(items):
    identity = {}
    for item in items:
        key, sep, value = item.partition("=")
        if not sep or not key:
            raise ValueError(f"bad --identity {item!r}; expected KEY=VALUE")
        identity[key] = value
    return identity


def main(argv=None):
    parser = argparse.ArgumentParser(description="Reconcile BlackOut SharedPreferences over adb + root.")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--serial")
    parser.add_argument("--identity", action="append", default=[])
    parser.add_argument("--check-manifest", action="store_true")
    parser.add_argument("action", nargs="?", choices=("plan", "apply", "dump"))
    args = parser.parse_args(argv)

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    check_manifest(manifest)
    if args.check_manifest:
        return 0
    if not args.action:
        parser.error("action is required unless --check-manifest is set")

    identity = parse_identity(args.identity)
    device = deploy.AdbDevice(args.serial)
    prefs.verify_identity(device, identity)
    deploy.require_root(device)
    if args.action == "dump":
        return dump(device, manifest)
    return reconcile(device, manifest, apply=args.action == "apply")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"blackout: {exc}", file=sys.stderr)
        raise SystemExit(1)
