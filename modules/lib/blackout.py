"""Reconcile BlackOut (com.umutk.blackout) SharedPreferences and Vector remote prefs over adb + root.

Merges declared keys into `/data/data/<package>/shared_prefs/<file>` while
preserving undeclared keys (such as backup_uri). When Vector's
`/data/adb/lspd/config/modules_config.db` is present, also syncs the full
merged preference map into Vector remote preferences (`group = "blackout"`)
using Java `ObjectOutputStream` encoding, so BlackOut's `ModernEntry` always
receives the settings even on builds (such as v0.38) whose APK omits
`XposedServiceProvider`.
"""

import argparse
import base64
import json
from pathlib import Path
import sqlite3
import struct
import sys
import tempfile
import xml.etree.ElementTree as ET

import deploy
import prefs

VECTOR_DB = "/data/adb/lspd/config/modules_config.db"

_JAVA_BOOL = bytes.fromhex(
    "aced0005737200116a6176612e6c616e672e426f6f6c65616e"
    "cd207280d59cfaee0200015a000576616c75657870"
)
_JAVA_INT = bytes.fromhex(
    "aced0005737200116a6176612e6c616e672e496e7465676572"
    "12e2a0a4f781873802000149000576616c756578720010"
    "6a6176612e6c616e672e4e756d62657286ac951d0b94e08b0200007870"
)
_JAVA_FLOAT = bytes.fromhex(
    "aced00057372000f6a6176612e6c616e672e466c6f6174"
    "daedc9a2db3cf0ec02000146000576616c756578720010"
    "6a6176612e6c616e672e4e756d62657286ac951d0b94e08b0200007870"
)
_JAVA_HASHSET = bytes.fromhex(
    "aced0005737200116a6176612e7574696c2e48617368536574"
    "ba44859596b8b7340300007870770c"
)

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


def encode_java(value):
    """Serialize a SharedPreferences value as a Java ObjectOutputStream blob for Vector."""
    if isinstance(value, bool):
        return _JAVA_BOOL + bytes([1 if value else 0])
    if isinstance(value, int):
        return _JAVA_INT + struct.pack(">i", value)
    if isinstance(value, float):
        return _JAVA_FLOAT + struct.pack(">f", value)
    if isinstance(value, str):
        raw = value.encode("utf-8")
        return b"\xac\xed\x00\x05\x74" + struct.pack(">H", len(raw)) + raw
    if isinstance(value, list):
        items = sorted(set(value))
        cap = max(16, len(items) * 2)
        out = bytearray(_JAVA_HASHSET)
        out += struct.pack(">IfI", cap, 0.75, len(items))
        for item in items:
            raw = item.encode("utf-8")
            out += b"\x74" + struct.pack(">H", len(raw)) + raw
        out += b"\x78"
        return bytes(out)
    raise ValueError(f"unsupported Vector remote pref type {type(value).__name__}")


def reconcile_vector_db(conn, package, group, decoded_prefs):
    """Upsert `decoded_prefs` into Vector's `configs` table and return changed keys."""
    existing = dict(
        conn.execute(
            'SELECT "key", data FROM configs WHERE module_pkg_name = ? AND user_id = 0 AND "group" = ?',
            (package, group),
        ).fetchall()
    )
    changed = []
    for key, value in sorted(decoded_prefs.items()):
        blob = encode_java(value)
        if existing.get(key) != blob:
            conn.execute(
                'INSERT OR REPLACE INTO configs (module_pkg_name, user_id, "group", "key", data) '
                "VALUES (?, 0, ?, ?, ?)",
                (package, group, key, blob),
            )
            changed.append(key)
    return changed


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


def _read_device_bytes(device, path):
    if not prefs.exists(device, path):
        return b""
    encoded = deploy.root_shell(device, "base64", path)
    return base64.b64decode("".join(encoded.split()))


def sync_vector_remote_prefs(device, package, group, decoded_prefs, apply):
    """Reconcile Vector's `modules_config.db` remote prefs when Vector is installed."""
    if not prefs.exists(device, VECTOR_DB):
        return []
    with tempfile.TemporaryDirectory() as tmpdir:
        local_db = Path(tmpdir) / "modules_config.db"
        for suffix in ("", "-wal", "-shm"):
            raw = _read_device_bytes(device, VECTOR_DB + suffix)
            if raw or suffix == "":
                (Path(tmpdir) / ("modules_config.db" + suffix)).write_bytes(raw)
        conn = sqlite3.connect(str(local_db))
        try:
            changed = reconcile_vector_db(conn, package, group, decoded_prefs)
            if not changed or not apply:
                conn.rollback()
                return changed
            conn.commit()
            conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            conn.close()
            conn = None
            prefs.push(device, VECTOR_DB, local_db.read_bytes(), "0", mode="600", dir_mode="700")
            deploy.root_shell(device, "rm", "-f", VECTOR_DB + "-wal", VECTOR_DB + "-shm")
            return changed
        finally:
            if conn is not None:
                conn.close()


def reconcile(device, manifest, apply):
    package = manifest["package"]
    group = Path(manifest["file"]).stem
    prefs.require_package(device, package)
    path = prefs_path(manifest)
    current = prefs.read(device, path)
    values = normalize_sets(manifest["settings"])
    xml_changed = same_ignoring_set_order(current, values)
    _, preview_merged = prefs.merge(current, values)
    vector_changed = sync_vector_remote_prefs(device, package, group, decode_xml(preview_merged), apply=False)

    if not xml_changed and not vector_changed:
        print(f"BlackOut ({package}): match")
        return 0
    if xml_changed:
        print(f"BlackOut ({package}): set {', '.join(xml_changed)}")
    if vector_changed:
        print(f"BlackOut ({package}) Vector remote prefs: sync {', '.join(vector_changed)} (reboot to reload)")
    if not apply:
        return 3

    deploy.root_shell(device, "am", "force-stop", "--user", "0", package)
    current = prefs.read(device, path)
    _, merged = prefs.merge(current, values)
    if xml_changed:
        prefs.push(device, path, prefs.serialize(merged), prefs.app_uid(device, package))
    if vector_changed or xml_changed:
        sync_vector_remote_prefs(device, package, group, decode_xml(merged), apply=True)
    # Launch BlackOut once so SettingsMirror also syncs on builds that support it.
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
