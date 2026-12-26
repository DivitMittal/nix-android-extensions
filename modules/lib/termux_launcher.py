"""Declarative Termux Launcher settings over root ADB.

Termux Launcher stores its UI settings across Android SharedPreferences XML
files, and its only in-app restore path is the Import settings file picker.
This reconciler merges a curated set of keys into those stores as root while
the launcher is temporarily disabled so Android cannot respawn it mid-write.

Supported value forms in each store:
  - primitives: bool, int, float, str, list[str] (string set), None (remove)
  - explicit typed value: {"type": "long"|"int"|"float"|"boolean"|"string"|"set", "value": ...}
  - semantic JSON string: {"json": <object|list>}
  - deep-merged JSON object: {"jsonMerge": <object>}

An optional `pinnedItems` file is reconciled against `main.app_launcher_pinned_items_v2`
using semantic JSON comparison and a readable folder/item diff on `plan`. It replaces
the whole pinned list.

`folders` and `dock` own only part of that list instead. Declared folders are stored
under ids starting with `nix-`; everything else on the phone (other folders, dock order,
icon overrides) is kept. An app named in a declared folder is taken out of the others.
"""

import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

import deploy
import prefs

PACKAGE_NAME = re.compile(r"[A-Za-z]\w*(?:\.[A-Za-z_]\w*)+")
STORE_NAME = re.compile(r"[A-Za-z0-9_.-]+")
APP_REF = re.compile(r"[\w.:]+(?:/[\w.$]+)?")
PINNED_KEY = "app_launcher_pinned_items_v2"

# Mirrors the launcher's LauncherConfigRepository and PinnedFolderItem. It dissolves a
# folder of fewer than two apps on load and cuts one off after 36.
PINNED_SCHEMA = 5
FOLDER_APPS = range(2, 37)
FOLDER_LOOK = {"rows": 3, "columns": 3, "tintOverrideEnabled": False, "tintColor": -14671840}
OWNED_PREFIX = "nix-"

# Stores `dump` reads; `main` aliases `<package>_preferences`.
DUMP_STORES = ("main", "dock_layouts", "layouts", "termux_fonts", "termux_privileged_policy")

# Keys that are runtime state, history, caches, secrets or one-shot migrations.
VOLATILE = re.compile(
    r"(_usage_stats|_stats_v1|_query_memory|_sort_state|_answered_other|back_stack_state"
    r"|return_state|current_session|last_notification_id|last_pending_intent|_shown$"
    r"|keyboard_turned_off|managed_wallpaper_|extra_keys_default_offered|x11_defaults_applied"
    r"|^wallpaper_enabled_|^first_run_|^first_boot_tour_|_number_since_boot$|_prompted$"
    r"|_migrat|\.migrated$|_done$|_adopted|_version$|^setup_|_tips_done|_healed$|_nudge$|_seen$"
    r"|_reset_card|_pinned_once$|_dropped_|_snapshot$|_token$|^tai_gpu_probe|_cleaned_|_retired_"
    r"|wall_last_page|_written$|keyboard_open|_forgotten$|^glass_reset|_sentinel|^terl_upgrade"
    r"|weather_location|_applied_at$|keyboard_float_|in_app_keyboard_floating_)"
)

EXPLICIT_TYPES = {"boolean", "int", "long", "float", "string", "set"}


def store_path(package, name):
    filename = f"{package}_preferences" if name == "main" else name
    return f"/data/user/0/{package}/shared_prefs/{filename}.xml"


def deep_merge(base, patch):
    """Recursively merge dict `patch` into dict `base` (non-mutating)."""
    result = dict(base)
    for key, value in patch.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def compact_json(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False)


def _node_summary(node):
    if node is None:
        return "(unset)"
    if node.tag == "boolean":
        return node.get("value") == "true"
    if node.tag in ("int", "long"):
        return int(node.get("value"))
    if node.tag == "float":
        return float(node.get("value"))
    if node.tag == "string":
        return node.text or ""
    if node.tag == "set":
        return sorted(prefs.strings_of(node))
    return node.get("value")


def _parse_json_node(node):
    if node is None or node.tag != "string":
        return None
    try:
        return json.loads(node.text or "")
    except json.JSONDecodeError:
        return None


def _folder_label(fid):
    return fid if fid.startswith(OWNED_PREFIX) else fid[:8]


def describe_pinned_diff(current_obj, desired_obj):
    """Human-readable summary of differences in `app_launcher_pinned_items_v2`."""
    if not isinstance(current_obj, dict) or not isinstance(desired_obj, dict):
        return [f"{PINNED_KEY}: (non-object or unset) -> (pinnedItems JSON)"]
    lines = []
    cur_items = current_obj.get("items", [])
    des_items = desired_obj.get("items", [])
    if cur_items != des_items:
        lines.append(f"{PINNED_KEY}.items: {len(cur_items)} -> {len(des_items)} pinned items")
    cur_folders = {f["id"]: f for f in current_obj.get("folders", []) if isinstance(f, dict) and "id" in f}
    des_folders = {f["id"]: f for f in desired_obj.get("folders", []) if isinstance(f, dict) and "id" in f}
    added_f = sorted(set(des_folders) - set(cur_folders))
    removed_f = sorted(set(cur_folders) - set(des_folders))
    if added_f:
        lines.append(f"{PINNED_KEY}.folders: +{len(added_f)} folder(s)")
    if removed_f:
        lines.append(f"{PINNED_KEY}.folders: -{len(removed_f)} folder(s)")
    lines += [f"{PINNED_KEY}.folder[{_folder_label(fid)}]: new" for fid in added_f if fid.startswith(OWNED_PREFIX)]
    lines += [f"{PINNED_KEY}.folder[{_folder_label(fid)}]: gone" for fid in removed_f]
    for fid in sorted(set(cur_folders) & set(des_folders)):
        cf, df = cur_folders[fid], des_folders[fid]
        if cf == df:
            continue
        c_apps = {(a.get("packageName"), a.get("activityName")) for a in cf.get("apps", [])}
        d_apps = {(a.get("packageName"), a.get("activityName")) for a in df.get("apps", [])}
        added_a = sorted(p for p, _ in (d_apps - c_apps))
        removed_a = sorted(p for p, _ in (c_apps - d_apps))
        parts = []
        if added_a:
            parts.append("+" + ",".join(added_a))
        if removed_a:
            parts.append("-" + ",".join(removed_a))
        if not parts:
            parts.append("metadata/order changed")
        lines.append(f"{PINNED_KEY}.folder[{_folder_label(fid)}]: {' '.join(parts)}")
    if not lines:
        lines.append(f"{PINNED_KEY}: top-level metadata changed")
    return lines


# ------------------------------------------------------------------ owned folders

def app_id(entry):
    """The launcher's own identity for an app entry (AppRef.stableId)."""
    base = f"{entry.get('packageName', '')}/{entry.get('activityName', '')}"
    if entry.get("userId", -1) >= 0:
        return f"{base}#user={entry['userId']}"
    if entry.get("clonedProfile") and entry.get("userSerialNumber", -1) >= 0:
        return f"{base}#userSerial={entry['userSerialNumber']}"
    return base


def resolve_app(ref, launchable):
    """App ids of a declared ref: `package/activity` as is, `package` as each icon it has."""
    if "/" in ref:
        return [ref]
    return [f"{ref}/{activity}" for activity in launchable.get(ref, [])]


def resolve_folders(folders, launchable):
    """{folder id: (title, app ids)} for the declared folders the launcher would keep."""
    resolved = {}
    for name, folder in folders.items():
        ids = [i for ref in folder["apps"] for i in resolve_app(ref, launchable)]
        if len(ids) >= FOLDER_APPS.stop:
            raise ValueError(f"folder {name!r} has {len(ids)} icons, the launcher keeps {FOLDER_APPS.stop - 1}")
        if len(ids) in FOLDER_APPS:
            resolved[OWNED_PREFIX + name] = (folder["title"], ids)
    return resolved


def skipped(declared, launchable):
    """What of the declared folders and dock this phone can't show."""
    folders = declared["folders"] or {}
    refs = [ref for folder in folders.values() for ref in folder["apps"]] + declared["dock"]
    notes = [f"{ref} has no launcher icon" for ref in dict.fromkeys(refs) if not resolve_app(ref, launchable)]
    kept = resolve_folders(folders, launchable)
    return notes + [f"folder {name!r} needs two apps" for name in folders if OWNED_PREFIX + name not in kept]


def merge_pinned(current, declared, launchable):
    """`current` with the declared folders and dock apps set and everything else kept."""
    merged = copy.deepcopy(current)
    if merged.get("schemaVersion") != PINNED_SCHEMA:
        raise ValueError(f"pinned items schema {merged.get('schemaVersion')!r} is not {PINNED_SCHEMA}")
    items, folders = merged["items"], merged["folders"]

    if declared["folders"] is not None:
        wanted = resolve_folders(declared["folders"], launchable)
        claimed = {i for _, ids in wanted.values() for i in ids}
        entries = {app_id(app): app for folder in reversed(folders) for app in folder["apps"]}

        def members(ids):
            return [
                entries.get(i) or dict(zip(("packageName", "activityName"), i.split("/", 1)))
                for i in ids
            ]

        kept, dissolved = [], {}
        for folder in folders:
            fid = folder["id"]
            if fid in wanted:
                title, ids = wanted.pop(fid)
                kept.append({**folder, "title": title, "apps": members(ids)})
                continue
            if fid.startswith(OWNED_PREFIX):
                dissolved[fid] = []
                continue
            rest = [app for app in folder["apps"] if app_id(app) not in claimed]
            if len(rest) == len(folder["apps"]) or len(rest) in FOLDER_APPS:
                kept.append({**folder, "apps": rest})
            else:
                dissolved[fid] = rest
        kept += [
            {"id": fid, "title": title, **FOLDER_LOOK, "apps": members(ids)}
            for fid, (title, ids) in wanted.items()
        ]
        folders[:] = kept
        # As the launcher does it: the last app takes the place of its folder on the dock.
        items[:] = [
            new
            for item in items
            for new in (
                [{"type": "app", **app} for app in dissolved[item["folderId"]]]
                if item.get("type") == "folderRef" and item.get("folderId") in dissolved
                else [item]
            )
        ]

    docked = {app_id(item) for item in items if item.get("type") == "app"}
    for ref in declared["dock"]:
        ids = resolve_app(ref, launchable)
        if ids and docked.isdisjoint(ids):
            package, activity = ids[0].split("/", 1)
            items.append({"type": "app", "packageName": package, "activityName": activity})
    return merged


def parse_launchable(output):
    """{package: [activity]} from `cmd package query-activities --components`."""
    apps = {}
    for line in output.splitlines():
        package, sep, activity = prefs.normalize_component(line.strip()).partition("/")
        if sep and PACKAGE_NAME.fullmatch(package) and activity not in apps.setdefault(package, []):
            apps[package].append(activity)
    if not apps:
        raise RuntimeError(f"no launcher icons found on the phone: {output[:200]!r}")
    return apps


def read_launchable(device):
    """The same main-profile query the launcher fills its drawer from."""
    return parse_launchable(
        device.shell(
            "cmd", "package", "query-activities", "--components", "--user", "0",
            "-a", "android.intent.action.MAIN", "-c", "android.intent.category.LAUNCHER",
        )
    )


def _resolve_value(key, raw, current_node):
    """Turn a manifest value into a `prefs.merge`-compatible value and drift description."""
    if isinstance(raw, dict):
        keys = set(raw)
        if keys == {"json"}:
            desired_obj = raw["json"]
            current_obj = _parse_json_node(current_node)
            if current_obj == desired_obj:
                return (current_node.text or "") if current_node is not None else compact_json(desired_obj), []
            text = compact_json(desired_obj)
            if key == PINNED_KEY:
                return text, describe_pinned_diff(current_obj, desired_obj)
            return text, [f"{key}: {current_obj!r} -> {desired_obj!r}"]
        if keys == {"pinnedMerge", "launchable"}:
            text = (current_node.text or "") if current_node is not None else ""
            # A list that can't be read must not be replaced: it holds the phone's own folders.
            current_obj = json.loads(text) if text.strip() else {
                "schemaVersion": PINNED_SCHEMA, "items": [], "folders": [], "appIconOverrides": [],
            }
            merged_obj = merge_pinned(current_obj, raw["pinnedMerge"], raw["launchable"])
            if current_obj == merged_obj:
                return None if current_node is None else text, []
            return compact_json(merged_obj), describe_pinned_diff(current_obj, merged_obj)
        if keys == {"jsonMerge"}:
            patch = raw["jsonMerge"]
            current_obj = _parse_json_node(current_node)
            base = current_obj if isinstance(current_obj, dict) else {}
            merged_obj = deep_merge(base, patch)
            if current_obj == merged_obj:
                return (current_node.text or "") if current_node is not None else compact_json(merged_obj), []
            return compact_json(merged_obj), [f"{key}: {current_obj!r} -> {merged_obj!r}"]
        if keys == {"type", "value"}:
            return raw, None
        raise ValueError(f"unsupported dict value for {key}: {raw!r}")
    if isinstance(raw, list):
        return sorted(raw), None
    return raw, None


def plan_store(root, declared):
    """Return (drift_lines, new_root) for one store."""
    existing = {node.get("name"): node for node in root if node.get("name") is not None}
    resolved = {}
    custom_drift = {}
    for key, raw in declared.items():
        value, custom = _resolve_value(key, raw, existing.get(key))
        resolved[key] = value
        if custom is not None:
            custom_drift[key] = custom

    # Normalize existing string-set order when comparing so set order is never noisy.
    normalized_root = ET.Element("map")
    for node in root:
        if node.tag == "set" and node.get("name") in resolved:
            norm = ET.Element("set", {"name": node.get("name")})
            for item in sorted(prefs.strings_of(node)):
                child = ET.SubElement(norm, "string")
                child.text = item
            normalized_root.append(norm)
        else:
            normalized_root.append(node)

    changed, merged = prefs.merge(normalized_root, resolved)
    drift = []
    for key in changed:
        if key in custom_drift:
            drift.extend(custom_drift[key])
            continue
        before = _node_summary(existing.get(key))
        after_node = merged.find(f"./*[@name='{key}']")
        after = "(removed)" if after_node is None else _node_summary(after_node)
        drift.append(f"{key}: {before!r} -> {after!r}")
    return drift, merged


def check_manifest(manifest):
    expected_keys = {"package", "activity", "stores", "pinnedItems", "folders", "dock"}
    if set(manifest) != expected_keys:
        raise ValueError(f"manifest keys differ: {sorted(manifest)}")
    if not PACKAGE_NAME.fullmatch(manifest["package"]):
        raise ValueError(f"bad package name {manifest['package']!r}")
    if not manifest["activity"]:
        raise ValueError("activity must be non-empty")
    if not isinstance(manifest["stores"], dict):
        raise ValueError("stores must be an object")
    for store, entries in manifest["stores"].items():
        if not STORE_NAME.fullmatch(store):
            raise ValueError(f"bad store name {store!r}")
        if not isinstance(entries, dict):
            raise ValueError(f"store {store!r} must be an object")
        for key, raw in entries.items():
            if raw is None:
                continue
            if isinstance(raw, dict):
                keys = set(raw)
                if keys == {"type", "value"}:
                    if raw["type"] not in EXPLICIT_TYPES:
                        raise ValueError(f"unsupported type {raw['type']!r} for {store}.{key}")
                    prefs.element(key, raw)
                elif keys == {"json"}:
                    compact_json(raw["json"])
                elif keys == {"jsonMerge"}:
                    if not isinstance(raw["jsonMerge"], dict):
                        raise ValueError(f"jsonMerge for {store}.{key} must be an object")
                    compact_json(raw["jsonMerge"])
                else:
                    raise ValueError(f"unsupported dict form for {store}.{key}: {sorted(keys)}")
            else:
                prefs.element(key, raw)
    pinned = manifest["pinnedItems"]
    if pinned is not None:
        if not isinstance(pinned, dict):
            raise ValueError("pinnedItems must be a JSON object or null")
        if PINNED_KEY in manifest["stores"].get("main", {}):
            raise ValueError(f"do not set both pinnedItems and stores.main.{PINNED_KEY}")
    if owns_pinned(manifest):
        if pinned is not None or PINNED_KEY in manifest["stores"].get("main", {}):
            raise ValueError(f"folders and dock can't be set beside pinnedItems or stores.main.{PINNED_KEY}")
        check_apps(manifest["folders"] or {}, manifest["dock"])


def owns_pinned(manifest):
    return manifest["folders"] is not None or bool(manifest["dock"])


def check_apps(folders, dock):
    for ref in [ref for folder in folders.values() for ref in folder["apps"]] + dock:
        if not APP_REF.fullmatch(ref):
            raise ValueError(f"bad app {ref!r}, expected package or package/activity")
    seen = {}
    for name, folder in folders.items():
        if len(folder["apps"]) not in FOLDER_APPS:
            raise ValueError(f"folder {name!r} needs {FOLDER_APPS[0]} to {FOLDER_APPS[-1]} apps")
        for ref in folder["apps"]:
            package = ref.split("/")[0]
            others = seen.setdefault(package, {})
            if others and (ref in others or ref == package or package in others):
                raise ValueError(f"{ref} is in folder {name!r} and in {next(iter(others.values()))!r}")
            others[ref] = name


def _effective_stores(manifest, launchable):
    stores = {name: dict(entries) for name, entries in manifest["stores"].items()}
    if manifest["pinnedItems"] is not None:
        stores.setdefault("main", {})[PINNED_KEY] = {"json": manifest["pinnedItems"]}
    elif owns_pinned(manifest):
        stores.setdefault("main", {})[PINNED_KEY] = {
            "pinnedMerge": {"folders": manifest["folders"], "dock": manifest["dock"]},
            "launchable": launchable,
        }
    return stores


# ------------------------------------------------------------------ nix dump

def _nix_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("${", "\\${") + '"'


def _nix_key(key):
    return key if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_'-]*", key) else _nix_str(key)


def _nix_value(node):
    tag = node.tag
    if tag == "boolean":
        return "true" if node.get("value") == "true" else "false"
    if tag == "int":
        return str(int(node.get("value")))
    if tag == "long":
        return f'{{ type = "long"; value = {int(node.get("value"))}; }}'
    if tag == "float":
        return repr(float(node.get("value")))
    if tag == "set":
        return "[" + " ".join(_nix_str(s) for s in sorted(prefs.strings_of(node))) + "]"
    return _nix_str(node.text or "")


def dump_stores(store_roots, include_pinned=False):
    out = ["{"]
    for name, root in store_roots.items():
        nodes = {}
        for node in root:
            key = node.get("name")
            if not key or VOLATILE.search(key):
                continue
            if not include_pinned and name == "main" and key == PINNED_KEY:
                continue
            nodes[key] = node
        if not nodes:
            continue
        out.append(f"  {_nix_key(name)} = {{")
        out.extend(f"    {_nix_key(k)} = {_nix_value(nodes[k])};" for k in sorted(nodes))
        out.append("  };")
    out.append("}")
    return "\n".join(out)


# ------------------------------------------------------------------ reconcile

def reconcile(device, manifest, apply):
    package = manifest["package"]
    launchable = {}
    if owns_pinned(manifest):
        launchable = read_launchable(device)
        for note in skipped(manifest, launchable):
            print(f"note: {note}")
    stores = _effective_stores(manifest, launchable)
    changes = {}
    for name, declared in stores.items():
        path = store_path(package, name)
        raw = prefs.read_raw(device, path)
        root = ET.fromstring(raw) if raw.strip() else ET.Element("map")
        drift, merged = plan_store(root, declared)
        if drift:
            changes[name] = (path, hashlib.sha256(raw).hexdigest(), merged, drift)

    if not changes:
        print("termux-launcher: matches")
        return 0
    for name, (_, _, _, drift) in changes.items():
        print(f"[{name}]")
        for line in drift:
            print(f"  {line}")
    if not apply:
        return 3

    uid = prefs.app_uid(device, package)
    with prefs.home_app_stopped(device, package, manifest["activity"]):
        for name, (path, sha, merged, _) in changes.items():
            prefs.push(device, path, prefs.serialize(merged), uid, expected_sha256=sha)

    for name, declared in stores.items():
        root = prefs.read(device, store_path(package, name))
        drift, _ = plan_store(root, declared)
        if drift:
            raise RuntimeError(f"termux-launcher [{name}]: still has drift after apply: {drift}")
    print("termux-launcher: applied (open terminal sessions were closed)")
    return 0


def parse_identity(items):
    identity = {}
    for item in items:
        key, sep, value = item.partition("=")
        if not sep or not key:
            raise SystemExit(f"bad --identity {item!r}, expected prop=value")
        identity[key] = value
    return identity


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--identity", action="append", default=[], help="prop=value device must report")
    parser.add_argument("--serial", help="ADB device serial")
    parser.add_argument("--check-manifest", action="store_true", help="validate manifest without a device")
    parser.add_argument("--include-pinned", action="store_true", help="include app_launcher_pinned_items_v2 in dump")
    parser.add_argument("action", nargs="?", choices=["plan", "apply", "dump", "dump-pinned"])
    args = parser.parse_args(argv)

    manifest = json.loads(args.manifest.read_text())
    check_manifest(manifest)
    if args.check_manifest:
        return 0
    if not args.serial or not args.action:
        parser.error("--serial and action (plan|apply|dump|dump-pinned) are required")

    device = deploy.AdbDevice(args.serial)
    prefs.verify_identity(device, parse_identity(args.identity))
    prefs.require_package(device, manifest["package"])
    deploy.require_root(device)

    if args.action == "dump":
        roots = {name: prefs.read(device, store_path(manifest["package"], name)) for name in DUMP_STORES}
        print(dump_stores(roots, include_pinned=args.include_pinned))
        return 0
    if args.action == "dump-pinned":
        root = prefs.read(device, store_path(manifest["package"], "main"))
        node = root.find(f"./string[@name='{PINNED_KEY}']")
        if node is None or not (node.text or "").strip():
            raise SystemExit(f"{PINNED_KEY} is not set on device")
        print(json.dumps(json.loads(node.text), indent=2, ensure_ascii=False))
        return 0

    return reconcile(device, manifest, apply=(args.action == "apply"))


if __name__ == "__main__":
    sys.exit(main())
