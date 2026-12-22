"""Device-free checks for the SharedPreferences helpers."""

import subprocess
import unittest
import xml.etree.ElementTree as ET

import prefs


class FakeDevice:
    def __init__(self, pidof_output=""):
        self.calls = []
        self.pidof_output = pidof_output

    def shell(self, *args):
        self.calls.append(args)
        if len(args) >= 3 and args[0] == "su" and args[1] == "-c" and args[2].startswith("pidof "):
            if not self.pidof_output:
                raise subprocess.CalledProcessError(1, args)
            return self.pidof_output
        return ""


class MergeTests(unittest.TestCase):
    def test_merge_keeps_other_keys_and_is_idempotent(self):
        root = ET.fromstring('<map><string name="other">x</string><boolean name="a" value="false" /></map>')
        changed, merged = prefs.merge(root, {"a": True, "f": 1.5})
        self.assertEqual(changed, ["a", "f"])
        self.assertEqual(merged.find("./string[@name='other']").text, "x")
        self.assertEqual(prefs.merge(merged, {"a": True, "f": 1.5})[0], [])

    def test_merge_string_set(self):
        root = ET.fromstring('<map><set name="fd_apps"><string>com.example</string></set></map>')
        changed, merged = prefs.merge(root, {"fd_apps": ["com.android.vending"]})
        self.assertEqual(changed, ["fd_apps"])
        self.assertEqual(prefs.strings_of(merged.find("./set[@name='fd_apps']")), ["com.android.vending"])
        self.assertEqual(prefs.merge(merged, {"fd_apps": ["com.android.vending"]})[0], [])

    def test_merge_preserves_numeric_tags_and_supports_long_and_removal(self):
        root = ET.fromstring('<map><long name="stamp" value="99" /><string name="drop">x</string></map>')
        changed, merged = prefs.merge(
            root,
            {"stamp": 5, "explicit": {"type": "long", "value": 42}, "drop": None, "missing": None},
        )
        self.assertEqual(changed, ["stamp", "explicit", "drop"])
        self.assertEqual(merged.find("./long[@name='stamp']").get("value"), "5")
        self.assertEqual(merged.find("./long[@name='explicit']").get("value"), "42")
        self.assertIsNone(merged.find("./*[@name='drop']"))

    def test_home_app_stopped_disables_and_restores_on_error(self):
        device = FakeDevice()
        with self.assertRaises(RuntimeError):
            with prefs.home_app_stopped(device, "com.example.home", "com.example.Home", settle_seconds=0):
                raise RuntimeError("boom")
        cmds = [c[2] for c in device.calls]
        self.assertEqual(cmds[0], "pm disable-user --user 0 com.example.home")
        self.assertEqual(cmds[1], "am force-stop --user 0 com.example.home")
        self.assertIn("pm enable --user 0 com.example.home", cmds)
        self.assertIn("cmd role add-role-holder --user 0 android.app.role.HOME com.example.home 0", cmds)
        self.assertIn("am start -n com.example.home/com.example.Home", cmds)


if __name__ == "__main__":
    unittest.main()
