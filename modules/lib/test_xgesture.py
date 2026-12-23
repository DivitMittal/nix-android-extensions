"""Device-free tests for the XGesture DataStore + SharedPreferences reconciler."""

import unittest

import xgesture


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


if __name__ == "__main__":
    unittest.main()
