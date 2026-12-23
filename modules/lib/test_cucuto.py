"""Device-free tests for the Cucuto packs, contacts, and DataStore reconciler."""

import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

import cucuto

SCHEMA = """
CREATE TABLE repositories (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    url TEXT NOT NULL,
    name TEXT NOT NULL,
    isDefault INTEGER NOT NULL,
    enabled INTEGER NOT NULL,
    authType TEXT NOT NULL,
    addedAt INTEGER NOT NULL
);
CREATE TABLE installed_packs (
    packId TEXT NOT NULL PRIMARY KEY,
    version TEXT NOT NULL,
    name TEXT NOT NULL,
    path TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    sizeBytes INTEGER NOT NULL,
    source TEXT NOT NULL,
    repositoryUrl TEXT,
    downloadUrl TEXT,
    fileName TEXT,
    bundleId TEXT,
    installedAt INTEGER NOT NULL,
    bundleName TEXT,
    bundleVersion TEXT
);
CREATE TABLE contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    displayName TEXT,
    isGroup INTEGER NOT NULL DEFAULT 0,
    groupPolicy TEXT NOT NULL DEFAULT 'GROUP',
    androidLookupKey TEXT,
    androidDisplayName TEXT,
    shuffleSeed INTEGER NOT NULL,
    createdAt INTEGER NOT NULL,
    updatedAt INTEGER NOT NULL
);
CREATE TABLE contact_keys (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    contactId INTEGER NOT NULL,
    packageName TEXT NOT NULL,
    value TEXT NOT NULL,
    kind TEXT NOT NULL,
    displayName TEXT,
    lastSeenAt INTEGER
);
CREATE TABLE assignments (
    contactId INTEGER NOT NULL PRIMARY KEY,
    packId TEXT NOT NULL,
    characterId TEXT NOT NULL,
    disabledClips TEXT NOT NULL,
    hapticOverride TEXT,
    updatedAt INTEGER NOT NULL
);
CREATE TABLE phone_ringtones (
    contactId INTEGER NOT NULL PRIMARY KEY,
    packId TEXT,
    characterId TEXT,
    mode TEXT NOT NULL,
    variant TEXT,
    updatedAt INTEGER NOT NULL,
    followsVoice INTEGER NOT NULL DEFAULT 1,
    rules TEXT,
    choice TEXT NOT NULL DEFAULT 'CHARACTER'
);
"""


class CucutoTests(unittest.TestCase):
    def make_pack(self, root):
        pack_dir = Path(root) / "frog-pack"
        (pack_dir / "characters" / "frog" / "clips").mkdir(parents=True)
        (pack_dir / "pack.json").write_text(
            json.dumps(
                {
                    "formatVersion": 1,
                    "id": "app.example.pack",
                    "name": "Example Pack",
                    "version": "1.0.0",
                    "characters": [{"id": "frog", "name": "Frog"}],
                }
            ),
            encoding="utf-8",
        )
        (pack_dir / "characters" / "frog" / "clips" / "ribbit.ogg").write_bytes(b"OggS")
        return pack_dir

    def test_reconcile_db_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            pack_dir = self.make_pack(tmpdir)
            manifest = {
                "package": "app.mauri.cucuto",
                "datastore": "settings",
                "settings": {"routing_enabled": True},
                "repositories": [
                    {
                        "url": "https://cucuto.mauri.app/repo/index.json",
                        "name": "Cucuto demo packs",
                        "isDefault": True,
                        "enabled": True,
                        "authType": "NONE",
                    }
                ],
                "packs": [{"name": "example", "dir": str(pack_dir), "repositoryUrl": None, "downloadUrl": None}],
                "removeUndeclaredPacks": False,
                "contacts": [
                    {
                        "displayName": "Alice",
                        "isGroup": False,
                        "groupPolicy": "GROUP",
                        "keys": [
                            {"packageName": "com.whatsapp", "kind": "PHONE_JID", "value": "12345@s.whatsapp.net"}
                        ],
                        "voice": {
                            "packId": "app.example.pack",
                            "characterId": "frog",
                            "disabledClips": [],
                            "hapticOverride": None,
                        },
                        "ringtone": {
                            "packId": "app.example.pack",
                            "characterId": "frog",
                            "mode": "RANDOM",
                            "variant": None,
                            "followsVoice": True,
                            "rules": None,
                            "choice": "CHARACTER",
                        },
                    }
                ],
            }
            cucuto.check_manifest(manifest)

            conn = sqlite3.connect(":memory:")
            conn.executescript(SCHEMA)
            first = cucuto.reconcile_db(conn, manifest, manifest["contacts"], now_ms=1000)
            self.assertTrue(first)
            second = cucuto.reconcile_db(conn, manifest, manifest["contacts"], now_ms=2000)
            self.assertEqual(second, [])

            # Updating voice assignment changes only the assignment row.
            manifest["contacts"][0]["voice"]["characterId"] = "bird"
            third = cucuto.reconcile_db(conn, manifest, manifest["contacts"], now_ms=3000)
            self.assertEqual(third, ["voice update Alice -> app.example.pack:bird"])
            conn.close()

    def test_pack_without_manifest_rejected(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(ValueError):
                cucuto.pack_metadata(tmpdir)


if __name__ == "__main__":
    unittest.main()
