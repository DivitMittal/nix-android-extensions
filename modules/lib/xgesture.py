"""Reconcile XGesture (com.slideindex.app) DataStore and SharedPreferences over adb + root.

Supports:
- Scalar preferences in `files/datastore/slide_index_settings.preferences_pb`
- Typed edge trigger handles (`left`/`right`/`bottom`/`top` -> `*_trigger_handles`)
- Typed edge gesture rules (`gesture_rules`)
- Automatic sync of startup mirror XMLs (`gesture_service_enabled_mirror.xml`,
  `predictive_back_startup_mirror.xml`, `shake_enabled_mirror.xml`)
- External SharedPreferences stores (`dock_settings.xml`,
  `multitouch_gesture_settings.xml`, `physical_key_gesture_settings.xml`, etc.)
"""

import argparse
import base64
import json
from pathlib import Path
import sys

import datastore
import deploy
import prefs

HANDLE_SEP = "\x1e"
RULE_SEP = "\x1f"

SIDES = {"left": 0, "right": 1, "bottom": 2, "top": 3}
SIDE_NAMES = {v: k for k, v in SIDES.items()}

TRIGGER_MODES = {
    "default": -1,
    "on_release": 0,
    "continuous": 1,
    "immediate": 2,
}
TRIGGER_MODE_NAMES = {v: k for k, v in TRIGGER_MODES.items()}

TRIGGER_TYPES = {
    "short_swipe_in": 0,
    "short_swipe_up_right": 1,
    "short_swipe_down_right": 2,
    "short_swipe_up": 3,
    "short_swipe_down": 4,
    "short_long_press": 5,
    "short_single_tap": 6,
    "short_swipe_in_up": 7,
    "short_swipe_in_down": 8,
    "short_swipe_in_and_back": 9,
    "long_swipe_in": 10,
    "long_swipe_up_right": 11,
    "long_swipe_down_right": 12,
    "long_swipe_up": 13,
    "long_swipe_down": 14,
    "long_long_press": 15,
    "long_single_tap": 16,
    "long_swipe_in_up": 17,
    "long_swipe_in_down": 18,
    "short_swipe_in_hover": 19,
    "short_swipe_up_right_hover": 20,
    "short_swipe_down_right_hover": 21,
    "short_swipe_up_hover": 22,
    "short_swipe_down_hover": 23,
    "short_double_tap": 24,
    "short_swipe_up_in": 25,
    "short_swipe_down_in": 26,
    "long_swipe_up_in": 27,
    "long_swipe_down_in": 28,
    "short_swipe_up_and_back": 29,
    "short_swipe_down_and_back": 30,
}
TRIGGER_TYPE_NAMES = {v: k for k, v in TRIGGER_TYPES.items()}

ACTION_TYPES = {
    "open_index": 0,
    "launch_app": 1,
    "quick_launcher": 2,
    "task_switcher": 3,
    "back": 4,
    "home": 5,
    "recents": 6,
    "none": 7,
    "close_current_app": 8,
    "free_window_current_app": 9,
    "click_passthrough": 10,
    "flashlight": 11,
    "adjust_volume": 12,
    "adjust_brightness": 13,
    "launch_assistant": 14,
    "launch_shortcut": 15,
    "toggle_mute": 16,
    "media_play_pause": 17,
    "media_previous": 18,
    "media_next": 19,
    "previous_app": 20,
    "open_notifications": 21,
    "open_quick_settings": 22,
    "lock_screen": 23,
    "screenshot": 24,
    "power_menu": 25,
    "keep_screen_on": 26,
    "scroll_to_top": 27,
    "scroll_to_bottom": 28,
    "shell_command_panel": 29,
    "quick_tools_overlay": 31,
    "toggle_dnd": 32,
    "screen_record": 33,
    "toggle_wifi": 34,
    "toggle_mobile_data": 35,
    "switch_input_method": 36,
    "widget_popup_overlay": 37,
    "floating_pointer": 38,
    "simulate_pointer_swipe": 39,
    "pointer_gesture_recorder": 40,
    "pointer_realtime_gesture": 41,
    "open_floating_pointer_radial_menu": 42,
    "open_stash_panel": 43,
    "execute_shell_command": 44,
    "fullscreen_screenshot_pick": 45,
    "search_panel": 46,
    "lock_screen_and_silence_ring": 47,
    "lock_screen_and_mute_all": 48,
    "open_clipboard_panel": 49,
    "corner_inner_cancel": 50,
    "corner_inner_pin_wheel": 51,
    "snooze_overlays": 52,
    "honeycomb_launcher": 53,
    "regional_screenshot_pick": 54,
    "clipboard_pick": 55,
    "app_ring_launcher": 56,
    "open_clipboard_float": 57,
    "holographic_launcher": 58,
    "volume_panel": 59,
    "screen_translate": 60,
    "remind_1m": 61,
    "remind_3m": 62,
    "remind_5m": 63,
    "remind_10m": 64,
    "remind_15m": 65,
    "universal_copy": 66,
    "freezer_panel": 67,
    "refreeze": 68,
    "toggle_auto_brightness": 69,
    "remind": 70,
    "voice_search": 71,
    "widget_component": 147,
}
ACTION_TYPE_NAMES = {v: k for k, v in ACTION_TYPES.items()}

MIRROR_XMLS = {
    "service_enabled": ("gesture_service_enabled_mirror", "service_enabled"),
    "predictive_back_enabled": ("predictive_back_startup_mirror", "predictive_back_enabled"),
    "shake_gestures_enabled": ("shake_enabled_mirror", "shake_enabled"),
}

DEFAULT_DESIGN = "0\x1f0.0\x1f0.0\x1f-1493339028\x1f0.0\x1f0\x1f0.0\x1f-1493339028\x1f0.0\x1f-855804820\x1f"


def _fmt_float(value):
    f = float(value)
    return str(f)


def resolve_trigger(value):
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    if isinstance(value, str) and value in TRIGGER_TYPES:
        return TRIGGER_TYPES[value]
    raise ValueError(f"unknown trigger type {value!r}")


def resolve_action(value):
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    if isinstance(value, str) and value in ACTION_TYPES:
        return ACTION_TYPES[value]
    raise ValueError(f"unknown action type {value!r}")


def resolve_trigger_mode(value):
    if isinstance(value, int) and not isinstance(value, bool):
        if value not in TRIGGER_MODE_NAMES:
            raise ValueError(f"unknown triggerMode {value!r}")
        return value
    if isinstance(value, str) and value in TRIGGER_MODES:
        return TRIGGER_MODES[value]
    raise ValueError(f"unknown triggerMode {value!r}")


def decode_handle(raw):
    parts = raw.split(HANDLE_SEP)
    if not (4 <= len(parts) <= 13):
        return None
    edge_width = parts[10] if len(parts) > 10 else ""
    return {
        "id": parts[0],
        "topFraction": float(parts[1]),
        "heightFraction": float(parts[2]),
        "enabled": parts[3] == "1",
        "alignOppositeSide": (parts[4] == "1") if len(parts) > 4 else True,
        "shortSwipeDistanceDp": float(parts[5]) if len(parts) > 5 and parts[5] else 60.0,
        "longSwipeDistanceDp": float(parts[6]) if len(parts) > 6 and parts[6] else 120.0,
        "design": parts[7] if len(parts) > 7 and parts[7] else DEFAULT_DESIGN,
        "rectanglePresetState": parts[8] if len(parts) > 8 else "",
        "alignOppositeDesign": (parts[9] == "1") if len(parts) > 9 else True,
        "edgeWidthDp": float(edge_width) if edge_width else None,
        "alignOppositeGestures": (parts[11] == "1") if len(parts) > 11 else True,
        "passthrough": (parts[12] == "1") if len(parts) > 12 else False,
    }


def default_handle(side, handle_id="default"):
    if side == "bottom":
        return {
            "id": handle_id,
            "topFraction": 0.05,
            "heightFraction": 0.9,
            "enabled": False,
            "alignOppositeSide": False,
            "shortSwipeDistanceDp": 60.0,
            "longSwipeDistanceDp": 120.0,
            "design": DEFAULT_DESIGN,
            "rectanglePresetState": "",
            "alignOppositeDesign": False,
            "edgeWidthDp": None,
            "alignOppositeGestures": True,
            "passthrough": False,
        }
    if side == "top":
        return {
            "id": handle_id,
            "topFraction": 0.0,
            "heightFraction": 1.0,
            "enabled": False,
            "alignOppositeSide": False,
            "shortSwipeDistanceDp": 60.0,
            "longSwipeDistanceDp": 120.0,
            "design": DEFAULT_DESIGN,
            "rectanglePresetState": "",
            "alignOppositeDesign": False,
            "edgeWidthDp": None,
            "alignOppositeGestures": True,
            "passthrough": False,
        }
    return {
        "id": handle_id,
        "topFraction": 0.3,
        "heightFraction": 0.38,
        "enabled": True,
        "alignOppositeSide": True,
        "shortSwipeDistanceDp": 60.0,
        "longSwipeDistanceDp": 120.0,
        "design": DEFAULT_DESIGN,
        "rectanglePresetState": "",
        "alignOppositeDesign": True,
        "edgeWidthDp": None,
        "alignOppositeGestures": True,
        "passthrough": False,
    }


def encode_handle(handle):
    fields = [
        handle["id"],
        _fmt_float(handle["topFraction"]),
        _fmt_float(handle["heightFraction"]),
        "1" if handle["enabled"] else "0",
        "1" if handle["alignOppositeSide"] else "0",
        _fmt_float(handle["shortSwipeDistanceDp"]),
        _fmt_float(handle["longSwipeDistanceDp"]),
        handle.get("design", DEFAULT_DESIGN),
        handle.get("rectanglePresetState", ""),
        "1" if handle["alignOppositeDesign"] else "0",
        "" if handle.get("edgeWidthDp") is None else _fmt_float(handle["edgeWidthDp"]),
        "1" if handle["alignOppositeGestures"] else "0",
    ]
    encoded = HANDLE_SEP.join(fields)
    if handle.get("passthrough"):
        encoded += HANDLE_SEP + "1"
    return encoded


def merge_handles(side, current_list, declared_handles):
    """Merge declared handles by ID into existing raw handle strings."""
    by_id = {}
    order = []
    unparsed = []
    for raw in current_list or []:
        parsed = decode_handle(raw)
        if parsed is None:
            unparsed.append(raw)
            continue
        by_id[parsed["id"]] = parsed
        order.append(parsed["id"])
    for spec in declared_handles:
        hid = spec["id"]
        base = by_id.get(hid, default_handle(side, hid))
        merged = dict(base)
        for key, value in spec.items():
            if value is not None:
                merged[key] = value
        if hid not in by_id:
            order.append(hid)
        by_id[hid] = merged
    return unparsed + [encode_handle(by_id[hid]) for hid in order]


def decode_rule(raw):
    positions = [i for i, ch in enumerate(raw) if ch == RULE_SEP]
    if len(positions) < 8:
        return None
    head_end = positions[4]
    tail_start = positions[-3]
    if tail_start <= head_end:
        return None
    head = raw[:head_end].split(RULE_SEP)
    body = raw[head_end + 1 : tail_start]
    tail = raw[tail_start + 1 :].split(RULE_SEP)
    if len(head) != 5 or len(tail) != 3:
        return None
    side_idx = int(head[1])
    if side_idx not in SIDE_NAMES:
        return None
    trigger_id = int(head[3])
    action_id = int(head[4])
    mode_id = int(tail[2])
    return {
        "id": head[0],
        "side": SIDE_NAMES[side_idx],
        "handleId": head[2],
        "trigger": TRIGGER_TYPE_NAMES.get(trigger_id, trigger_id),
        "action": ACTION_TYPE_NAMES.get(action_id, action_id),
        "body": body,
        "priority": int(tail[0]),
        "enabled": tail[1] == "1",
        "triggerMode": TRIGGER_MODE_NAMES.get(mode_id, mode_id),
    }


def encode_rule(spec):
    side = spec["side"]
    if side not in SIDES:
        raise ValueError(f"unknown side {side!r}")
    handle_id = spec.get("handleId", "default")
    trigger_id = resolve_trigger(spec["trigger"])
    action_id = resolve_action(spec["action"])
    mode_id = resolve_trigger_mode(spec.get("triggerMode", "default"))
    rule_id = spec.get("id") or f"slot-{side}-{handle_id}-{trigger_id}"
    return RULE_SEP.join(
        [
            rule_id,
            str(SIDES[side]),
            handle_id,
            str(trigger_id),
            str(action_id),
            spec.get("body", ""),
            str(int(spec.get("priority", 0))),
            "1" if spec.get("enabled", True) else "0",
            str(mode_id),
        ]
    )


def merge_rules(current_list, declared_rules, replace_all=False):
    if replace_all:
        return sorted(encode_rule(r) for r in declared_rules)
    by_id = {}
    unparsed = []
    for raw in current_list or []:
        parsed = decode_rule(raw)
        if parsed is None:
            unparsed.append(raw)
        else:
            by_id[parsed["id"]] = raw
    for spec in declared_rules:
        encoded = encode_rule(spec)
        rule_id = encoded.split(RULE_SEP, 1)[0]
        by_id[rule_id] = encoded
    return unparsed + [by_id[k] for k in sorted(by_id)]


def check_manifest(manifest):
    required = {"package", "datastore", "settings", "triggers", "gestures", "replaceRules", "stores"}
    if set(manifest) != required:
        raise ValueError(f"manifest keys differ: expected {sorted(required)}, got {sorted(manifest)}")
    if not isinstance(manifest["package"], str) or not manifest["package"]:
        raise ValueError("package must be a non-empty string")
    if not manifest["datastore"].replace("_", "").isalnum():
        raise ValueError(f"bad datastore name {manifest['datastore']!r}")
    for key, value in manifest["settings"].items():
        datastore.encode_value(value)
    for side, handles in manifest["triggers"].items():
        if side not in SIDES:
            raise ValueError(f"unknown trigger side {side!r}")
        for handle in handles:
            if not isinstance(handle.get("id"), str) or not handle["id"]:
                raise ValueError(f"trigger handle on {side} missing id")
            encode_handle({**default_handle(side, handle["id"]), **handle})
    for rule in manifest["gestures"]:
        encode_rule(rule)
    for store_name, values in manifest["stores"].items():
        if not store_name.replace("_", "").replace(".", "").isalnum():
            raise ValueError(f"bad store name {store_name!r}")
        for key, value in values.items():
            if value is None:
                continue
            if isinstance(value, dict) and set(value) == {"json"}:
                json.dumps(value["json"], separators=(",", ":"))
            else:
                prefs.element(key, value)


def _normalize_store_values(values):
    out = {}
    for key, value in values.items():
        if isinstance(value, dict) and set(value) == {"json"}:
            out[key] = json.dumps(value["json"], separators=(",", ":"))
        else:
            out[key] = value
    return out


def datastore_path(manifest):
    return f"/data/data/{manifest['package']}/files/datastore/{manifest['datastore']}.preferences_pb"


def read_datastore(device, path):
    if not prefs.exists(device, path):
        return b""
    encoded = deploy.root_shell(device, "base64", path)
    return base64.b64decode("".join(encoded.split()))


def build_datastore_updates(current_bytes, manifest):
    updates = dict(manifest["settings"])
    for side in ("left", "right", "bottom", "top"):
        declared = manifest["triggers"].get(side) or []
        if not declared:
            continue
        key = f"{side}_trigger_handles"
        current_list = datastore.get(current_bytes, key)
        updates[key] = merge_handles(side, current_list, declared)
    if manifest["gestures"] or manifest["replaceRules"]:
        current_rules = datastore.get(current_bytes, "gesture_rules")
        updates["gesture_rules"] = merge_rules(current_rules, manifest["gestures"], manifest["replaceRules"])
    return updates


def _same_set_key(current_bytes, key, wanted):
    current = datastore.get(current_bytes, key)
    if isinstance(wanted, list) and key in (
        "gesture_rules",
        "left_trigger_handles",
        "right_trigger_handles",
        "bottom_trigger_handles",
        "top_trigger_handles",
    ):
        return isinstance(current, list) and set(current) == set(wanted)
    return False


def pending_changes(device, manifest):
    """Return (datastore keys, merged datastore, [(store, path, keys, merged XML)]) still to write."""
    package = manifest["package"]
    ds_raw = read_datastore(device, datastore_path(manifest))
    ds_updates = build_datastore_updates(ds_raw, manifest)
    # Ignore pure ordering differences on set-valued DataStore keys.
    effective_ds_updates = {
        k: v for k, v in ds_updates.items() if not _same_set_key(ds_raw, k, v)
    }
    ds_changed, ds_merged = datastore.merge(ds_raw, effective_ds_updates)

    xml_plans = []
    # Keep startup mirror XMLs aligned with declared DataStore booleans.
    all_stores = dict(manifest["stores"])
    for ds_key, (mirror_store, mirror_key) in MIRROR_XMLS.items():
        if ds_key in manifest["settings"] and isinstance(manifest["settings"][ds_key], bool):
            merged_mirror = dict(all_stores.get(mirror_store, {}))
            merged_mirror.setdefault(mirror_key, manifest["settings"][ds_key])
            all_stores[mirror_store] = merged_mirror

    for store_name, raw_values in sorted(all_stores.items()):
        path = f"/data/data/{package}/shared_prefs/{store_name}.xml"
        changed, merged = prefs.merge(prefs.read(device, path), _normalize_store_values(raw_values))
        if changed:
            xml_plans.append((store_name, path, changed, merged))
    return ds_changed, ds_merged, xml_plans


def reconcile(device, manifest, apply):
    package = manifest["package"]
    prefs.require_package(device, package)
    ds_changed, _, xml_plans = pending_changes(device, manifest)

    if not ds_changed and not xml_plans:
        print(f"XGesture ({package}): match")
        return 0

    if ds_changed:
        print(f"XGesture ({package}) datastore: set {', '.join(ds_changed)}")
    for store_name, _, changed, _ in xml_plans:
        print(f"XGesture ({package}) {store_name}.xml: set {', '.join(changed)}")
    if not apply:
        return 3

    # Force-stopping drops XGesture's accessibility service, so note it first.
    services = [s for s in prefs.accessibility_services(device) if s.startswith(f"{package}/")]
    uid = prefs.app_uid(device, package)
    deploy.root_shell(device, "am", "force-stop", "--user", "0", package)

    # XGesture's Vector module binds its bridge service from system_server, which starts the
    # app again right after a force-stop, so the write has to end with another one.
    ds_changed, ds_merged, xml_plans = pending_changes(device, manifest)
    files = [(datastore_path(manifest), ds_merged, "600", "700")] if ds_changed else []
    files += [(path, prefs.serialize(merged), "660", "771") for _, path, _, merged in xml_plans]
    prefs.write_while_stopped(device, package, files, uid)
    if services:
        prefs.restore_accessibility(device, package, services)

    ds_changed, _, xml_plans = pending_changes(device, manifest)
    if ds_changed or xml_plans:
        left = ds_changed + [f"{store_name}.xml" for store_name, _, _, _ in xml_plans]
        raise RuntimeError(f"{', '.join(left)} did not match after XGesture restarted")
    print(f"XGesture ({package}): applied and restarted")
    return 0


def dump(device, manifest):
    package = manifest["package"]
    prefs.require_package(device, package)
    ds_raw = read_datastore(device, datastore_path(manifest))
    scalars = {}
    triggers = {}
    gestures = []
    for key, value, _ in datastore.entries(ds_raw):
        if key is None:
            continue
        if key.endswith("_trigger_handles") and isinstance(value, list):
            side = key.removesuffix("_trigger_handles")
            triggers[side] = [decode_handle(item) for item in value]
        elif key == "gesture_rules" and isinstance(value, list):
            gestures = sorted(
                (r for item in value if (r := decode_rule(item)) is not None),
                key=lambda r: r["id"],
            )
        else:
            scalars[key] = value
    stores_out = {}
    for name in ("dock_settings", "multitouch_gesture_settings", "physical_key_gesture_settings"):
        path = f"/data/data/{package}/shared_prefs/{name}.xml"
        if prefs.exists(device, path):
            root = prefs.read(device, path)
            stores_out[name] = {
                node.get("name"): (
                    node.get("value") == "true"
                    if node.tag == "boolean"
                    else int(node.get("value"))
                    if node.tag in ("int", "long")
                    else float(node.get("value"))
                    if node.tag == "float"
                    else node.text or ""
                    if node.tag == "string"
                    else prefs.strings_of(node)
                )
                for node in root
                if node.get("name") is not None
            }
    print(
        json.dumps(
            {
                "settings": dict(sorted(scalars.items())),
                "triggers": triggers,
                "gestures": gestures,
                "stores": stores_out,
            },
            indent=2,
            sort_keys=False,
        )
    )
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
    parser = argparse.ArgumentParser(description="Reconcile XGesture configuration over adb + root.")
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
        print(f"xgesture: {exc}", file=sys.stderr)
        raise SystemExit(1)
