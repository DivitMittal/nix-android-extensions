"""Device-free checks for the vector-module prefs reconciler."""

from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

import vectorprefs


def manifest(module):
    store = vectorprefs.STORES[module]
    key = "sample" if store.get("freeform") else next(iter(store["settings"]))
    return {"package": store["package"], "file": store["file"], "settings": {key: True}}


class SnapshotTests(unittest.TestCase):
    def test_wal_snapshot_leaves_no_sidecars(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "modules_config.db"
            source = Path(directory) / "source.db"
            with closing(sqlite3.connect(source)) as db:
                db.execute("PRAGMA journal_mode=WAL")
                db.execute('CREATE TABLE configs (module_pkg_name, user_id, "group", key, data)')
                db.execute("INSERT INTO configs VALUES (?, ?, ?, ?, ?)",
                           ("app", "0", "features", "flag", vectorprefs.java_boolean(True)))
                db.commit()
            path.write_bytes(source.read_bytes())
            self.assertEqual(vectorprefs.vector_read(path, "app", "features"), {"flag": True})
            self.assertEqual(list(path.parent.glob("modules_config.db*")), [path])


class ManifestTests(unittest.TestCase):
    def test_known_modules_accept(self):
        for module in vectorprefs.STORES:
            vectorprefs.check_manifest(manifest(module))

    def test_rejects_unknown_setting(self):
        bad = manifest("waenhancer")
        bad["settings"]["not_a_switch"] = True
        with self.assertRaisesRegex(ValueError, "unknown"):
            vectorprefs.check_manifest(bad)

    def test_rejects_wrong_type(self):
        bad = manifest("instaeclipse")
        bad["settings"]["isGhostSeen"] = "yes"
        with self.assertRaisesRegex(ValueError, "bool"):
            vectorprefs.check_manifest(bad)

    def test_rejects_wrong_file(self):
        bad = manifest("instaeclipse")
        bad["file"] = "instaeclipse_settings.json"
        with self.assertRaisesRegex(ValueError, "prefs file"):
            vectorprefs.check_manifest(bad)

    def test_rejects_unknown_package(self):
        bad = manifest("waenhancer")
        bad["package"] = "com.example.other"
        with self.assertRaisesRegex(ValueError, "unknown module"):
            vectorprefs.check_manifest(bad)

    def test_path_uses_the_declared_file(self):
        item = manifest("instaeclipse")
        self.assertEqual(
            vectorprefs.prefs_path(item),
            "/data/data/ps.reso.instaeclipse/shared_prefs/instaeclipse_prefs.xml",
        )

    def test_telgami_uses_the_remote_store(self):
        item = manifest("telgami")
        vectorprefs.check_manifest(item)
        self.assertEqual(vectorprefs.vector_group(item), "features")

    def test_xgesture_uses_the_datastore(self):
        item = manifest("xgesture")
        vectorprefs.check_manifest(item)
        self.assertEqual(vectorprefs.datastore_name(item), "slide_index_settings")
        self.assertEqual(
            vectorprefs.prefs_path(item),
            "/data/data/com.slideindex.app/files/datastore/slide_index_settings.preferences_pb",
        )

    def test_cucuto_uses_the_settings_datastore(self):
        item = manifest("cucuto")
        vectorprefs.check_manifest(item)
        self.assertEqual(
            vectorprefs.prefs_path(item),
            "/data/data/app.mauri.cucuto/files/datastore/settings.preferences_pb",
        )

    def test_blackout_and_aanext_use_shared_prefs(self):
        blackout = manifest("blackout")
        aanext = manifest("aanext")
        vectorprefs.check_manifest(blackout)
        vectorprefs.check_manifest(aanext)
        self.assertEqual(
            vectorprefs.prefs_path(blackout),
            "/data/data/com.umutk.blackout/shared_prefs/blackout.xml",
        )
        self.assertEqual(
            vectorprefs.prefs_path(aanext),
            "/data/data/io.github.rushiranpise.aanext/shared_prefs/settings.xml",
        )

    def test_boolean_round_trip(self):
        self.assertTrue(vectorprefs.read_boolean(vectorprefs.java_boolean(True)))
        self.assertFalse(vectorprefs.read_boolean(vectorprefs.java_boolean(False)))
        self.assertIsNone(vectorprefs.read_boolean(b"not java"))

    def test_java_round_trip_all_types_and_freeform_modules(self):
        for val in (True, False, 0, 15000, 10**12, 1.5, "com.rosan.installer.x.revived", ["a", "b"]):
            decoded = vectorprefs.java_decode(vectorprefs.java_encode(val))
            self.assertTrue(vectorprefs._same_vector_value(decoded, val), f"failed for {val!r}: got {decoded!r}")
        for name in ("onextbox", "rex", "cleanshare", "amznkiller", "eta", "inxlocker"):
            store = vectorprefs.STORES[name]
            vectorprefs.check_manifest(
                {
                    "package": store["package"],
                    "file": store["file"],
                    "settings": {"flag": True, "count": 3, "label": "ok", "items": ["x"]},
                }
            )


if __name__ == "__main__":
    unittest.main()
