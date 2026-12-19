"""Device-free checks for the NexFusion reconciler."""

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

import nexfusion
import vectorprefs

BUNDLE = "io.github.a092devs.nexfusion.bundle.m1"


def manifest(**extra):
    base = {
        "package": "io.github.a092devs.nexfusion",
        "sources": {
            "morphe-nexfusion": {
                "name": "morphe-nexfusion",
                "url": "DivitMittal/morphe-nexfusion",
                "prerelease": False,
                "enabled": True,
                "version": "1.0.2",
            }
        },
        "patches": {BUNDLE: {"com.bereal.ft": {"Hide ads": False, "Don't ask for contacts": True}}},
    }
    base.update(extra)
    return base


class ManifestTests(unittest.TestCase):
    def test_accepts_example(self):
        nexfusion.check_manifest(manifest())

    def test_rejects_bad_source_url(self):
        bad = manifest()
        bad["sources"]["morphe-nexfusion"]["url"] = "http://example.com/bundle.json"
        with self.assertRaisesRegex(ValueError, "url"):
            nexfusion.check_manifest(bad)

    def test_accepts_bundle_json_url(self):
        ok = manifest()
        ok["sources"]["morphe-nexfusion"]["url"] = "https://example.com/bundle.json"
        nexfusion.check_manifest(ok)

    def test_rejects_non_bool_switch(self):
        bad = manifest()
        bad["patches"][BUNDLE]["com.bereal.ft"]["Hide ads"] = "no"
        with self.assertRaisesRegex(ValueError, "bool"):
            nexfusion.check_manifest(bad)

    def test_rejects_bad_target_package(self):
        bad = manifest(patches={BUNDLE: {"not a package": {"x": True}}})
        with self.assertRaisesRegex(ValueError, "target package"):
            nexfusion.check_manifest(bad)


class SourceTests(unittest.TestCase):
    declared = manifest()["sources"]

    def test_adds_missing_source_and_keeps_others(self):
        current = [{"id": "default", "name": "NexFusion Patches", "url": "a092devs/Nexfusion-Patches"}]
        changed, merged = nexfusion.merge_sources(current, self.declared)
        self.assertEqual(changed, ["morphe-nexfusion"])
        self.assertEqual([e["id"] for e in merged], ["default", "morphe-nexfusion"])
        self.assertEqual(merged[0], current[0])
        self.assertEqual(merged[1]["provenance"], "CUSTOM")
        self.assertIsNone(merged[1]["installedVersion"])

    def test_updates_declared_fields_only(self):
        current = [
            {
                "id": "morphe-nexfusion",
                "name": "old",
                "url": "DivitMittal/m1-nexfusion",
                "prerelease": False,
                "enabled": False,
                "provenance": "CUSTOM",
                "installedVersion": "1.0.1",
                "lastRefreshTime": 42,
                "lastError": None,
            }
        ]
        changed, merged = nexfusion.merge_sources(current, self.declared)
        self.assertEqual(changed, ["morphe-nexfusion"])
        self.assertEqual(merged[0]["url"], "DivitMittal/morphe-nexfusion")
        self.assertTrue(merged[0]["enabled"])
        self.assertEqual(merged[0]["installedVersion"], "1.0.1")
        self.assertEqual(merged[0]["lastRefreshTime"], 42)

    def test_converged_source_is_unchanged(self):
        _, merged = nexfusion.merge_sources([], self.declared)
        changed, again = nexfusion.merge_sources(merged, self.declared)
        self.assertEqual(changed, [])
        self.assertEqual(again, merged)

    def test_version_gap(self):
        _, merged = nexfusion.merge_sources([], self.declared)
        self.assertEqual(nexfusion.version_gaps(merged, self.declared), [("morphe-nexfusion", "1.0.2", None)])
        merged[0]["installedVersion"] = "1.0.2"
        self.assertEqual(nexfusion.version_gaps(merged, self.declared), [])

    def test_sources_xml_round_trip_keeps_other_keys(self):
        root = ET.fromstring('<map><boolean name="other" value="true" /><string name="sources">[]</string></map>')
        _, merged = nexfusion.merge_sources(nexfusion.parse_sources(root), self.declared)
        written = nexfusion.sources_xml(root, merged)
        self.assertEqual(written.find("./boolean[@name='other']").get("value"), "true")
        self.assertEqual(nexfusion.parse_sources(written), merged)

    def test_missing_pref_reads_as_empty(self):
        self.assertEqual(nexfusion.parse_sources(ET.Element("map")), [])


class SwitchTests(unittest.TestCase):
    def test_rows_use_bundle_slash_patch_keys(self):
        rows = nexfusion.switch_rows(manifest()["patches"])
        self.assertEqual(
            rows,
            {"com.bereal.ft": {f"{BUNDLE}/Hide ads": False, f"{BUNDLE}/Don't ask for contacts": True}},
        )

    def test_drift_against_vector_database(self):
        db = Path(tempfile.mkdtemp()) / "modules_config.db"
        with sqlite3.connect(db) as conn:
            conn.execute('CREATE TABLE configs (module_pkg_name, user_id, "group", "key", data)')
            conn.execute(
                "INSERT INTO configs VALUES (?, '0', ?, ?, ?)",
                ("io.github.a092devs.nexfusion", "com.bereal.ft", f"{BUNDLE}/Hide ads", vectorprefs.java_boolean(False)),
            )
        rows = nexfusion.switch_rows(manifest()["patches"])
        drift = nexfusion.switch_drift(db, "io.github.a092devs.nexfusion", rows)
        self.assertEqual(drift, {"com.bereal.ft": [f"{BUNDLE}/Don't ask for contacts"]})

    def test_sql_text_escapes_quotes(self):
        self.assertEqual(vectorprefs.sql_text("Don't"), "'Don''t'")
        with self.assertRaises(ValueError):
            vectorprefs.sql_text("a\0b")


if __name__ == "__main__":
    unittest.main()
