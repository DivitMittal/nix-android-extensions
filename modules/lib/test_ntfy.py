"""Device-free tests for the ntfy SharedPreferences and AppDatabase reconciler."""

import sqlite3
import unittest

import ntfy

SCHEMA = """
CREATE TABLE Subscription (
    id INTEGER NOT NULL PRIMARY KEY,
    baseUrl TEXT NOT NULL,
    topic TEXT NOT NULL,
    instant INTEGER NOT NULL,
    mutedUntil INTEGER NOT NULL,
    minPriority INTEGER NOT NULL,
    autoDelete INTEGER NOT NULL,
    insistent INTEGER NOT NULL,
    lastNotificationId TEXT,
    icon TEXT,
    upAppId TEXT,
    upConnectorToken TEXT,
    displayName TEXT,
    dedicatedChannels INTEGER NOT NULL
);
CREATE TABLE User (
    baseUrl TEXT NOT NULL PRIMARY KEY,
    username TEXT NOT NULL,
    password TEXT NOT NULL
);
"""


class NtfyTests(unittest.TestCase):
    def test_valid_manifest_passes(self):
        ntfy.check_manifest(
            {
                "package": "io.heckel.ntfy",
                "settings": {"DarkMode": "2", "ConnectionProtocol": "ws", "UnifiedPushEnabled": True},
                "subscriptions": [{"baseUrl": "https://ntfy.sh", "topic": "homelab", "instant": True}],
            }
        )

    def test_reconcile_db_is_idempotent(self):
        conn = sqlite3.connect(":memory:")
        conn.executescript(SCHEMA)
        subs = [{"baseUrl": "https://ntfy.sh/", "topic": "alerts", "instant": True, "displayName": "Alerts"}]
        users = [{"baseUrl": "https://ntfy.sh/", "username": "div", "password": "secret"}]

        first = ntfy.reconcile_db(conn, subs, users)
        self.assertEqual(first, ["subscription add https://ntfy.sh/alerts", "user add https://ntfy.sh"])
        second = ntfy.reconcile_db(conn, subs, users)
        self.assertEqual(second, [])

        subs[0]["displayName"] = "Homelab Alerts"
        third = ntfy.reconcile_db(conn, subs, users)
        self.assertEqual(third, ["subscription update https://ntfy.sh/alerts"])
        conn.close()


if __name__ == "__main__":
    unittest.main()
