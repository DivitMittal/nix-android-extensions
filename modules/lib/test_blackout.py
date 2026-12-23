"""Device-free tests for the BlackOut SharedPreferences and Vector remote prefs reconciler."""

import sqlite3
import unittest
import xml.etree.ElementTree as ET

import blackout


class BlackOutTests(unittest.TestCase):
    def sample_manifest(self, **settings):
        return {
            "package": "com.umutk.blackout",
            "file": "blackout.xml",
            "settings": settings,
        }

    def test_valid_manifest_passes(self):
        blackout.check_manifest(
            self.sample_manifest(
                prefer="root",
                lsp_on=True,
                web_black=True,
                limit={"type": "float", "value": 56},
                tint=0,
                fd_apps=["com.moonshot.kimichat"],
                rc_com_example="a=b",
                ov_com_example="bg=000000",
                ovno_com_example=False,
                pgview_com_example=["android.webkit.WebView"],
            )
        )

    def test_invalid_prefer_rejected(self):
        with self.assertRaises(ValueError):
            blackout.check_manifest(self.sample_manifest(prefer="magic"))

    def test_invalid_switch_type_rejected(self):
        with self.assertRaises(ValueError):
            blackout.check_manifest(self.sample_manifest(lsp_on="yes"))

    def test_invalid_set_type_rejected(self):
        with self.assertRaises(ValueError):
            blackout.check_manifest(self.sample_manifest(fd_apps="com.example"))

    def test_set_comparison_ignores_order(self):
        root = ET.fromstring(
            '<map><set name="fd_apps"><string>b</string><string>a</string></set>'
            '<string name="prefer">root</string></map>'
        )
        changed = blackout.same_ignoring_set_order(
            root,
            blackout.normalize_sets({"fd_apps": ["a", "b"], "prefer": "root"}),
        )
        self.assertEqual(changed, [])

    def test_decode_xml_roundtrip(self):
        root = ET.fromstring(
            '<map>'
            '<string name="prefer">root</string>'
            '<boolean name="lsp_on" value="true" />'
            '<float name="pg_text" value="235.0" />'
            '<int name="tint" value="0" />'
            '<set name="fd_apps"><string>b</string><string>a</string></set>'
            '</map>'
        )
        self.assertEqual(
            blackout.decode_xml(root),
            {
                "prefer": "root",
                "lsp_on": True,
                "pg_text": 235.0,
                "tint": 0,
                "fd_apps": ["a", "b"],
            },
        )

    def test_reconcile_vector_db_is_idempotent(self):
        conn = sqlite3.connect(":memory:")
        conn.execute(
            'CREATE TABLE configs ('
            'module_pkg_name TEXT, user_id INTEGER, "group" TEXT, "key" TEXT, data BLOB, '
            'PRIMARY KEY (module_pkg_name, user_id, "group", "key"))'
        )
        values = {
            "lsp_on": True,
            "tint": 0,
            "pg_text": 235.0,
            "prefer": "root",
            "fd_apps": ["com.moonshot.kimichat"],
        }
        first = blackout.reconcile_vector_db(conn, "com.umutk.blackout", "blackout", values)
        self.assertEqual(sorted(first), sorted(values))
        second = blackout.reconcile_vector_db(conn, "com.umutk.blackout", "blackout", values)
        self.assertEqual(second, [])
        values["lsp_on"] = False
        third = blackout.reconcile_vector_db(conn, "com.umutk.blackout", "blackout", values)
        self.assertEqual(third, ["lsp_on"])
        conn.close()


if __name__ == "__main__":
    unittest.main()
