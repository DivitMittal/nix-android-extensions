"""Reconcile ntfy (io.heckel.ntfy) SharedPreferences and subscriptions over adb + root.

Merges declared keys into `shared_prefs/io.heckel.ntfy_preferences.xml` and
upserts declared subscriptions (and optional runtime-supplied users/tokens)
into `databases/AppDatabase`.
"""

import argparse
import base64
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import tempfile

import deploy
import prefs


def _subscription_id(base_url, topic):
    digest = hashlib.sha256(f"{base_url.rstrip('/')}/{topic}".encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big") & 0x7FFFFFFFFFFFFFFF


def check_subscriptions(subs):
    if not isinstance(subs, list):
        raise ValueError("subscriptions must be a list")
    for idx, sub in enumerate(subs):
        if not isinstance(sub, dict):
            raise ValueError(f"subscriptions[{idx}] must be an object")
        for field in ("baseUrl", "topic"):
            if not isinstance(sub.get(field), str) or not sub[field]:
                raise ValueError(f"subscriptions[{idx}] missing non-empty {field!r}")


def check_users(users):
    if not isinstance(users, list):
        raise ValueError("users must be a list")
    for idx, user in enumerate(users):
        if not isinstance(user, dict):
            raise ValueError(f"users[{idx}] must be an object")
        for field in ("baseUrl", "username", "password"):
            if not isinstance(user.get(field), str) or not user[field]:
                raise ValueError(f"users[{idx}] missing non-empty {field!r}")


def check_manifest(manifest):
    if set(manifest) != {"package", "settings", "subscriptions"}:
        raise ValueError("manifest must have package, settings, subscriptions")
    if not isinstance(manifest["package"], str) or not manifest["package"]:
        raise ValueError("package must be a non-empty string")
    for key, value in manifest["settings"].items():
        if value is not None:
            prefs.element(key, value)
    check_subscriptions(manifest["subscriptions"])


def reconcile_db(conn, subscriptions, users):
    changes = []
    for sub in subscriptions:
        base_url = sub["baseUrl"].rstrip("/")
        topic = sub["topic"]
        wanted = (
            1 if sub.get("instant", True) else 0,
            int(sub.get("minPriority", 0)),
            int(sub.get("autoDelete", -1)),
            int(sub.get("insistent", -1)),
            sub.get("displayName"),
            1 if sub.get("dedicatedChannels", False) else 0,
        )
        row = conn.execute(
            "SELECT id, instant, minPriority, autoDelete, insistent, displayName, dedicatedChannels "
            "FROM Subscription WHERE baseUrl = ? AND topic = ?",
            (base_url, topic),
        ).fetchone()
        if row is None:
            sub_id = _subscription_id(base_url, topic)
            conn.execute(
                "INSERT INTO Subscription "
                "(id, baseUrl, topic, instant, mutedUntil, minPriority, autoDelete, insistent, "
                "lastNotificationId, icon, upAppId, upConnectorToken, displayName, dedicatedChannels) "
                "VALUES (?, ?, ?, ?, 0, ?, ?, ?, NULL, NULL, NULL, NULL, ?, ?)",
                (sub_id, base_url, topic, wanted[0], wanted[1], wanted[2], wanted[3], wanted[4], wanted[5]),
            )
            changes.append(f"subscription add {base_url}/{topic}")
        elif row[1:] != wanted:
            conn.execute(
                "UPDATE Subscription SET instant = ?, minPriority = ?, autoDelete = ?, insistent = ?, "
                "displayName = ?, dedicatedChannels = ? WHERE id = ?",
                (*wanted, row[0]),
            )
            changes.append(f"subscription update {base_url}/{topic}")

    for user in users:
        base_url = user["baseUrl"].rstrip("/")
        wanted = (user["username"], user["password"])
        row = conn.execute("SELECT username, password FROM User WHERE baseUrl = ?", (base_url,)).fetchone()
        if row is None:
            conn.execute(
                "INSERT INTO User (baseUrl, username, password) VALUES (?, ?, ?)",
                (base_url, *wanted),
            )
            changes.append(f"user add {base_url}")
        elif row != wanted:
            conn.execute(
                "UPDATE User SET username = ?, password = ? WHERE baseUrl = ?",
                (*wanted, base_url),
            )
            changes.append(f"user update {base_url}")

    return changes


def _read_device_bytes(device, path):
    if not prefs.exists(device, path):
        return b""
    encoded = deploy.root_shell(device, "base64", path)
    return base64.b64decode("".join(encoded.split()))


def reconcile(device, manifest, extra_subs, users, apply):
    package = manifest["package"]
    prefs.require_package(device, package)

    xml_path = f"/data/data/{package}/shared_prefs/{package}_preferences.xml"
    current_xml = prefs.read(device, xml_path)
    xml_changed, merged_xml = prefs.merge(current_xml, manifest["settings"])

    subs = list(manifest["subscriptions"]) + list(extra_subs)
    db_path = f"/data/data/{package}/databases/AppDatabase"
    db_changes = []

    if subs or users:
        if not prefs.exists(device, db_path):
            raise RuntimeError(f"{db_path} does not exist yet; open ntfy once to initialize its database")
        with tempfile.TemporaryDirectory() as tmpdir:
            if apply:
                deploy.root_shell(device, "am", "force-stop", "--user", "0", package)
            local_db = Path(tmpdir) / "AppDatabase"
            for suffix in ("", "-wal", "-shm"):
                raw = _read_device_bytes(device, db_path + suffix)
                if raw or suffix == "":
                    (Path(tmpdir) / ("AppDatabase" + suffix)).write_bytes(raw)
            conn = sqlite3.connect(str(local_db))
            try:
                db_changes = reconcile_db(conn, subs, users)
                if not apply or not db_changes:
                    conn.rollback()
                else:
                    conn.commit()
                    conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
                    conn.close()
                    conn = None
                    uid = prefs.app_uid(device, package)
                    prefs.push(device, db_path, local_db.read_bytes(), uid, mode="660", dir_mode="771")
                    deploy.root_shell(device, "rm", "-f", db_path + "-wal", db_path + "-shm")
            finally:
                if conn is not None:
                    conn.close()

    if not xml_changed and not db_changes:
        print(f"ntfy ({package}): match")
        return 0
    if xml_changed:
        print(f"ntfy ({package}) prefs: set {', '.join(xml_changed)}")
    for change in db_changes:
        print(f"ntfy ({package}) db: {change}")
    if not apply:
        return 3

    uid = prefs.app_uid(device, package)
    if xml_changed:
        if not (subs or users):
            deploy.root_shell(device, "am", "force-stop", "--user", "0", package)
        current_xml = prefs.read(device, xml_path)
        _, merged_xml = prefs.merge(current_xml, manifest["settings"])
        prefs.push(device, xml_path, prefs.serialize(merged_xml), uid)
    return 0


def parse_identity(items):
    identity = {}
    for item in items:
        key, sep, value = item.partition("=")
        if not sep or not key:
            raise ValueError(f"bad --identity {item!r}; expected KEY=VALUE")
        identity[key] = value
    return identity


def main(argv=None):
    parser = argparse.ArgumentParser(description="Reconcile ntfy preferences and subscriptions over adb + root.")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--serial")
    parser.add_argument("--identity", action="append", default=[])
    parser.add_argument("--subscriptions-file", help="Optional JSON file of private subscriptions to merge.")
    parser.add_argument("--users-file", help="Optional JSON file of server auth credentials ({baseUrl, username, password}).")
    parser.add_argument("--check-manifest", action="store_true")
    parser.add_argument("action", nargs="?", choices=("plan", "apply"))
    args = parser.parse_args(argv)

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    check_manifest(manifest)
    extra_subs = []
    users = []
    if args.subscriptions_file:
        extra_subs = json.loads(Path(args.subscriptions_file).read_text(encoding="utf-8"))
        check_subscriptions(extra_subs)
    if args.users_file:
        users = json.loads(Path(args.users_file).read_text(encoding="utf-8"))
        check_users(users)
    if args.check_manifest:
        return 0
    if not args.action:
        parser.error("action is required unless --check-manifest is set")

    identity = parse_identity(args.identity)
    device = deploy.AdbDevice(args.serial)
    prefs.verify_identity(device, identity)
    deploy.require_root(device)
    return reconcile(device, manifest, extra_subs, users, apply=args.action == "apply")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"ntfy: {exc}", file=sys.stderr)
        raise SystemExit(1)
