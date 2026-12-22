"""Device-free tests for the Termux Launcher reconciler."""

import json
import unittest
import xml.etree.ElementTree as ET

import termux_launcher as tl

XML = b"""<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <int name="look.depth" value="18" />
    <long name="stamp" value="99" />
    <boolean name="fullscreen" value="false" />
    <string name="tint">a &amp; &quot;b&quot;</string>
    <set name="tags"><string>y</string><string>x</string></set>
    <string name="home">{"version":1,"dock_design":"glass_tray","portrait":{"dress.status_bar":false,"widget_columns":6}}</string>
    <string name="app_launcher_az_usage_stats_v1">{}</string>
    <int name="place.migrated" value="17" />
    <long name="wallpaper_motion_applied_at" value="1797764554419" />
    <float name="layout.portrait.keyboard_float_x" value="0.0" />
</map>
"""


class TermuxLauncherTests(unittest.TestCase):
    def test_plan_store_preserves_types_and_untouched_keys(self):
        root = ET.fromstring(XML)
        drift, merged = tl.plan_store(root, {"look.depth": 20, "stamp": 5, "fullscreen": False})
        self.assertEqual(len(drift), 2)
        self.assertEqual(merged.find("./int[@name='look.depth']").get("value"), "20")
        self.assertEqual(merged.find("./long[@name='stamp']").get("value"), "5")
        self.assertIsNotNone(merged.find("./string[@name='app_launcher_az_usage_stats_v1']"))

    def test_plan_store_noop_set_order_and_remove(self):
        root = ET.fromstring(XML)
        drift, _ = tl.plan_store(root, {"tint": 'a & "b"', "tags": ["x", "y"]})
        self.assertEqual(drift, [])
        drift, merged = tl.plan_store(root, {"tint": None, "missing": None})
        self.assertEqual(len(drift), 1)
        self.assertIsNone(merged.find("./*[@name='tint']"))

    def test_json_merge_preserves_phone_fields(self):
        root = ET.fromstring(XML)
        drift, merged = tl.plan_store(
            root,
            {"home": {"jsonMerge": {"dock_design": "glass_tray", "portrait": {"dress.status_bar": False}}}},
        )
        self.assertEqual(drift, [])
        drift, merged = tl.plan_store(
            root,
            {"home": {"jsonMerge": {"portrait": {"dress.status_bar": True}}}},
        )
        self.assertEqual(len(drift), 1)
        obj = json.loads(merged.find("./string[@name='home']").text)
        self.assertTrue(obj["portrait"]["dress.status_bar"])
        self.assertEqual(obj["portrait"]["widget_columns"], 6)

    def test_pinned_items_semantic_diff(self):
        current = {
            "schemaVersion": 5,
            "items": [{"type": "app", "packageName": "a"}],
            "folders": [{"id": "11111111-0000", "apps": [{"packageName": "p1", "activityName": "a1"}]}],
        }
        desired = {
            "schemaVersion": 5,
            "items": [{"type": "app", "packageName": "a"}],
            "folders": [
                {
                    "id": "11111111-0000",
                    "apps": [
                        {"packageName": "p1", "activityName": "a1"},
                        {"packageName": "p2", "activityName": "a2"},
                    ],
                }
            ],
        }
        root = ET.Element("map")
        node = ET.SubElement(root, "string", {"name": tl.PINNED_KEY})
        node.text = json.dumps(current)
        drift, _ = tl.plan_store(root, {tl.PINNED_KEY: {"json": desired}})
        self.assertEqual(drift, ["app_launcher_pinned_items_v2.folder[11111111]: +p2"])

    def test_dump_skips_volatile_and_pinned_by_default(self):
        root = ET.fromstring(XML)
        pinned = ET.SubElement(root, "string", {"name": tl.PINNED_KEY})
        pinned.text = "{}"
        out = tl.dump_stores({"main": root})
        self.assertIn('"look.depth" = 18;', out)
        self.assertIn('stamp = { type = "long"; value = 99; };', out)
        self.assertNotIn("usage_stats", out)
        self.assertNotIn("place.migrated", out)
        self.assertNotIn("wallpaper_motion_applied_at", out)
        self.assertNotIn("keyboard_float_x", out)
        self.assertNotIn(tl.PINNED_KEY, out)
        self.assertIn(tl.PINNED_KEY, tl.dump_stores({"main": root}, include_pinned=True))

    def test_check_manifest_rejects_duplicate_pinned(self):
        with self.assertRaises(ValueError):
            tl.check_manifest(
                {
                    "package": "com.termux.launcher.nix",
                    "activity": "com.termux.app.TermuxActivity",
                    "stores": {"main": {tl.PINNED_KEY: "{}"}},
                    "pinnedItems": {"schemaVersion": 5, "items": [], "folders": []},
                }
            )


if __name__ == "__main__":
    unittest.main()
