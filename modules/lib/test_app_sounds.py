"""Device-free tests for per-app notification channel sounds."""

from pathlib import Path
import subprocess
import tempfile
import unittest

import app_sounds


class AppSoundsTests(unittest.TestCase):
    def test_valid_manifest_passes(self):
        with tempfile.NamedTemporaryFile(suffix=".flac") as f:
            f.write(b"fLaC")
            f.flush()
            app_sounds.check_manifest(
                {
                    "groups": [
                        {
                            "id": "ai-agents",
                            "name": "AI Agents",
                            "file": f.name,
                            "packages": ["com.anthropic.claude", "com.openai.chatgpt"],
                            "minImportance": 3,
                        }
                    ]
                }
            )

    def test_duplicate_package_rejected(self):
        with tempfile.NamedTemporaryFile(suffix=".flac") as f:
            f.write(b"fLaC")
            f.flush()
            with self.assertRaises(ValueError):
                app_sounds.check_manifest(
                    {
                        "groups": [
                            {
                                "id": "a",
                                "name": "A",
                                "file": f.name,
                                "packages": ["com.anthropic.claude"],
                                "minImportance": 3,
                            },
                            {
                                "id": "b",
                                "name": "B",
                                "file": f.name,
                                "packages": ["com.anthropic.claude"],
                                "minImportance": 3,
                            },
                        ]
                    }
                )

    def test_awk_patch_updates_only_audible_target_channels(self):
        script = app_sounds.render_boot_script(
            [("com.anthropic.claude", 3, "content://media/external_primary/audio/media/42")]
        )
        # Extract the embedded awk program and run it on sample XML.
        start = script.index("awk '\n") + len("awk '\n")
        end = script.index("\n' \"$TMP_IN\"")
        awk_prog = script[start:end]

        sample_xml = """<notification-policy>
  <package name="com.anthropic.claude" uid="10064">
    <channel id="low" importance="2" sound="content://settings/system/notification_sound" />
    <channel id="completion" importance="4" sound="content://settings/system/notification_sound" />
    <channel id="deleted_ch" importance="4" deleted="true" sound="content://settings/system/notification_sound" />
  </package>
  <package name="com.other.app" uid="10065">
    <channel id="alert" importance="4" sound="content://settings/system/notification_sound" />
  </package>
</notification-policy>
"""
        result = subprocess.check_output(["awk", awk_prog], input=sample_xml, text=True)
        lines = result.splitlines()
        self.assertIn('id="low" importance="2" sound="content://settings/system/notification_sound"', lines[2])
        self.assertIn('id="completion" importance="4" sound="content://media/external_primary/audio/media/42"', lines[3])
        self.assertIn('id="deleted_ch" importance="4" deleted="true" sound="content://settings/system/notification_sound"', lines[4])
        self.assertIn('id="alert" importance="4" sound="content://settings/system/notification_sound"', lines[7])


if __name__ == "__main__":
    unittest.main()
