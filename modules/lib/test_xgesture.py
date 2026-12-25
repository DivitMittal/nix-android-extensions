"""Device-free tests for the XGesture DataStore + SharedPreferences reconciler."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import datastore
import prefs
import xgesture

PACKAGE = "com.slideindex.app"
SERVICE = f"{PACKAGE}/.service.SlideIndexAccessibilityService"
OTHERS = ["com.x8bit.bitwarden/.Accessibility.AccessibilityService", "com.wispr.flowapp/.service.FlowAccessibilityService"]

# `am force-stop` drops the app from the enabled accessibility services, and XGesture's
# system_server module starts it again at once: the new process caches the file it finds.
AM = """
echo stop >> "$PHONE/stops"
tr ':' '\\n' < "$PHONE/services" | grep -v '^com.slideindex.app/' | paste -sd: - > "$PHONE/services.new"
mv "$PHONE/services.new" "$PHONE/services"
cp "$STORE" "$PHONE/loaded"
"""
SETTINGS = """
case "$1 $3" in
  "get enabled_accessibility_services") cat "$PHONE/services" ;;
  "put enabled_accessibility_services") echo "$4" > "$PHONE/services" ;;
esac
"""


class XGestureTests(unittest.TestCase):
    def sample_manifest(self, **overrides):
        base = {
            "package": "com.slideindex.app",
            "datastore": "slide_index_settings",
            "settings": {"service_enabled": True, "privilege_mode": "root"},
            "triggers": {
                "left": [{"id": "default", "topFraction": 0.3, "heightFraction": 0.38, "enabled": True}],
                "right": [],
                "bottom": [],
                "top": [],
            },
            "gestures": [
                {
                    "side": "left",
                    "handleId": "default",
                    "trigger": "short_swipe_in",
                    "action": "back",
                    "enabled": True,
                    "triggerMode": "default",
                }
            ],
            "replaceRules": False,
            "stores": {
                "dock_settings": {"dock_enabled": False},
                "physical_key_gesture_settings": {"enabled": False},
            },
        }
        base.update(overrides)
        return base

    def test_valid_manifest_passes(self):
        xgesture.check_manifest(self.sample_manifest())

    def test_unknown_action_rejected(self):
        manifest = self.sample_manifest(
            gestures=[{"side": "left", "trigger": "short_swipe_in", "action": "teleport"}]
        )
        with self.assertRaises(ValueError):
            xgesture.check_manifest(manifest)

    def test_handle_roundtrip_preserves_design(self):
        raw = (
            "default\x1e0.3\x1e0.38\x1e1\x1e1\x1e60.0\x1e120.0\x1e"
            "custom_design\x1ecustom_rect\x1e1\x1e24.0\x1e1"
        )
        merged = xgesture.merge_handles(
            "left",
            [raw],
            [{"id": "default", "heightFraction": 0.45, "passthrough": True}],
        )
        decoded = xgesture.decode_handle(merged[0])
        self.assertEqual(decoded["heightFraction"], 0.45)
        self.assertEqual(decoded["design"], "custom_design")
        self.assertEqual(decoded["rectanglePresetState"], "custom_rect")
        self.assertEqual(decoded["edgeWidthDp"], 24.0)
        self.assertTrue(decoded["passthrough"])

    def test_gesture_rule_roundtrip_and_merge(self):
        existing = [
            "slot-left-default-0\x1f0\x1fdefault\x1f0\x1f4\x1f\x1f0\x1f1\x1f-1",
            "slot-left-default-4\x1f0\x1fdefault\x1f4\x1f147\x1fnotification_center\x1f0\x1f1\x1f0",
        ]
        merged = xgesture.merge_rules(
            existing,
            [
                {
                    "side": "left",
                    "handleId": "default",
                    "trigger": "short_swipe_in",
                    "action": "home",
                }
            ],
            replace_all=False,
        )
        decoded = {r["id"]: r for r in (xgesture.decode_rule(x) for x in merged)}
        self.assertEqual(decoded["slot-left-default-0"]["action"], "home")
        self.assertEqual(decoded["slot-left-default-4"]["action"], "widget_component")
        self.assertEqual(decoded["slot-left-default-4"]["body"], "notification_center")

    def test_replace_rules_drops_undeclared(self):
        existing = [
            "slot-left-default-0\x1f0\x1fdefault\x1f0\x1f4\x1f\x1f0\x1f1\x1f-1",
            "slot-right-default-0\x1f1\x1fdefault\x1f0\x1f4\x1f\x1f0\x1f1\x1f-1",
        ]
        merged = xgesture.merge_rules(
            existing,
            [{"side": "left", "trigger": "short_swipe_in", "action": "back"}],
            replace_all=True,
        )
        self.assertEqual(len(merged), 1)
        self.assertEqual(xgesture.decode_rule(merged[0])["side"], "left")


class FakePhone:
    """Runs the reconciler's shell commands for real, with `/data` moved to a temp directory."""

    def __init__(self, root):
        self.root = Path(root)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.store = self.root / f"data/data/{PACKAGE}/files/datastore/slide_index_settings.preferences_pb"
        self.store.parent.mkdir(parents=True)
        (self.root / "data/local/tmp").mkdir(parents=True)
        for name, body in {
            "su": 'shift; exec sh -c "$*"',
            "am": AM,
            "settings": SETTINGS,
            "pm": "echo package:/data/app/base.apk",
            "pidof": "echo 4242",
            "stat": "echo 10123",
            "chown": "",
            "restorecon": "",
        }.items():
            stub = self.bin / name
            stub.write_text(f"#!{shutil.which('sh')}\n{body}\n")
            stub.chmod(0o755)

    def shell(self, *args):
        args = [arg.replace("/data/", f"{self.root}/data/") for arg in args]
        env = {
            "PATH": f"{self.bin}:{os.environ['PATH']}",
            "PHONE": str(self.root),
            "STORE": str(self.store),
        }
        done = subprocess.run(args, check=True, capture_output=True, text=True, env=env)
        return done.stdout.strip().replace(f"{self.root}/data/", "/data/")

    def adb(self, command, source, target):
        assert command == "push"
        shutil.copy(source, target.replace("/data/", f"{self.root}/data/"))

    def services(self):
        return (self.root / "services").read_text().strip().split(":")


class ApplyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.phone = FakePhone(temp.name)
        handle = xgesture.default_handle("left")
        self.phone.store.write_bytes(
            datastore.merge(b"", {"left_trigger_handles": [xgesture.encode_handle(handle)], "app_owned": 7})[1]
        )
        (self.phone.root / "services").write_text(":".join([OTHERS[0], SERVICE, OTHERS[1]]) + "\n")
        self.manifest = {
            "package": PACKAGE,
            "datastore": "slide_index_settings",
            "settings": {},
            "triggers": {"left": [{"id": "default", "topFraction": 0.1, "longSwipeDistanceDp": 180.0}]},
            "gestures": [],
            "replaceRules": False,
            "stores": {"dock_settings": {"dock_enabled": False}},
        }
        # deploy.root_shell and prefs.read_raw go through FakePhone.shell; the DataStore is binary.
        for patch in (
            mock.patch("prefs.time.sleep"),
            mock.patch("xgesture.read_datastore", lambda device, path: device.store.read_bytes()),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def test_restarted_app_loads_the_new_values(self):
        self.assertEqual(xgesture.reconcile(self.phone, self.manifest, apply=True), 0)
        loaded = (self.phone.root / "loaded").read_bytes()
        handle = xgesture.decode_handle(datastore.get(loaded, "left_trigger_handles")[0])
        self.assertEqual((handle["topFraction"], handle["longSwipeDistanceDp"]), (0.1, 180.0))
        self.assertEqual(datastore.get(loaded, "app_owned"), 7)
        self.assertEqual(xgesture.reconcile(self.phone, self.manifest, apply=False), 0)

    def test_apply_keeps_every_accessibility_service(self):
        xgesture.reconcile(self.phone, self.manifest, apply=True)
        self.assertEqual(self.phone.services(), [*OTHERS, SERVICE])

    def test_apply_does_not_enable_a_service_that_was_off(self):
        (self.phone.root / "services").write_text(":".join(OTHERS) + "\n")
        xgesture.reconcile(self.phone, self.manifest, apply=True)
        self.assertEqual(self.phone.services(), OTHERS)

    def test_plan_does_not_stop_the_app(self):
        self.assertEqual(xgesture.reconcile(self.phone, self.manifest, apply=False), 3)
        self.assertFalse((self.phone.root / "stops").exists())

    def test_apply_fails_when_the_app_does_not_come_back(self):
        (self.phone.bin / "pidof").write_text(f"#!{shutil.which('sh')}\nexit 1\n")
        with self.assertRaisesRegex(RuntimeError, "did not come back"):
            xgesture.reconcile(self.phone, self.manifest, apply=True)


if __name__ == "__main__":
    unittest.main()
