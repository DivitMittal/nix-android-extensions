"""Reconcile Cucuto (app.mauri.cucuto) settings, sound packs, repositories,
and per-contact voice/ringtone assignments over adb + root.

After apply, launches Cucuto once so its `RoutingPublisher` compiles and
publishes the routing table to Vector/LSPosed remote preferences.
"""

import argparse
import base64
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import tarfile
import tempfile
import time

import datastore
import deploy
import prefs


def _now_ms():
    return int(time.time() * 1000)


def pack_metadata(pack_dir):
    """Read pack.json and compute deterministic sha256 + byte size of a pack directory."""
    root = Path(pack_dir)
    manifest_file = root / "pack.json"
    if not manifest_file.is_file():
        raise ValueError(f"pack directory {pack_dir} is missing pack.json")
    meta = json.loads(manifest_file.read_text(encoding="utf-8"))
    for field in ("id", "version", "name"):
        if not isinstance(meta.get(field), str) or not meta[field]:
            raise ValueError(f"{manifest_file}: missing non-empty string field {field!r}")
    hasher = hashlib.sha256()
    total_size = 0
    for file_path in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = file_path.relative_to(root).as_posix()
        data = file_path.read_bytes()
        total_size += len(data)
        hasher.update(rel.encode("utf-8") + b"\0" + data)
    return {
        "packId": meta["id"],
        "version": meta["version"],
        "name": meta["name"],
        "sha256": hasher.hexdigest(),
        "sizeBytes": total_size,
        "characters": [c["id"] for c in meta.get("characters", []) if isinstance(c, dict) and "id" in c],
    }


def check_contacts(contacts):
    if not isinstance(contacts, list):
        raise ValueError("contacts must be a list")
    for idx, contact in enumerate(contacts):
        if not isinstance(contact, dict):
            raise ValueError(f"contacts[{idx}] must be an object")
        if not isinstance(contact.get("displayName"), str) or not contact["displayName"]:
            raise ValueError(f"contacts[{idx}] missing non-empty displayName")
        for key in contact.get("keys", []):
            for field in ("kind", "value"):
                if not isinstance(key.get(field), str) or not key[field]:
                    raise ValueError(f"contact {contact['displayName']!r} key missing {field!r}")
        voice = contact.get("voice")
        if voice is not None:
            for field in ("packId", "characterId"):
                if not isinstance(voice.get(field), str) or not voice[field]:
                    raise ValueError(f"contact {contact['displayName']!r} voice missing {field!r}")


def check_manifest(manifest):
    required = {"package", "datastore", "settings", "repositories", "packs", "removeUndeclaredPacks", "contacts"}
    if set(manifest) != required:
        raise ValueError(f"manifest keys differ: expected {sorted(required)}, got {sorted(manifest)}")
    if not isinstance(manifest["package"], str) or not manifest["package"]:
        raise ValueError("package must be a non-empty string")
    if not manifest["datastore"].replace("_", "").isalnum():
        raise ValueError(f"bad datastore name {manifest['datastore']!r}")
    for value in manifest["settings"].values():
        datastore.encode_value(value)
    for repo in manifest["repositories"]:
        if not isinstance(repo.get("url"), str) or not repo["url"]:
            raise ValueError("repository missing url")
        if not isinstance(repo.get("name"), str) or not repo["name"]:
            raise ValueError("repository missing name")
    for pack in manifest["packs"]:
        pack_metadata(pack["dir"])
    check_contacts(manifest["contacts"])


def _deterministic_seed(name):
    return int.from_bytes(hashlib.sha256(name.encode("utf-8")).digest()[:4], "big") & 0x7FFFFFFF


def reconcile_db(conn, manifest, contacts, now_ms=None):
    """Apply repositories, packs, and contacts to an open SQLite connection.

    Returns a list of human-readable change descriptions.
    """
    now = _now_ms() if now_ms is None else now_ms
    changes = []
    package = manifest["package"]

    # 1. Repositories
    for repo in manifest["repositories"]:
        row = conn.execute(
            "SELECT id, name, isDefault, enabled, authType FROM repositories WHERE url = ?",
            (repo["url"],),
        ).fetchone()
        wanted = (
            repo["name"],
            1 if repo.get("isDefault", False) else 0,
            1 if repo.get("enabled", True) else 0,
            repo.get("authType", "NONE"),
        )
        if row is None:
            conn.execute(
                "INSERT INTO repositories (url, name, isDefault, enabled, authType, addedAt) VALUES (?, ?, ?, ?, ?, ?)",
                (repo["url"], *wanted, now),
            )
            changes.append(f"repo add {repo['url']}")
        elif row[1:] != wanted:
            conn.execute(
                "UPDATE repositories SET name = ?, isDefault = ?, enabled = ?, authType = ? WHERE id = ?",
                (*wanted, row[0]),
            )
            changes.append(f"repo update {repo['url']}")

    # 2. Installed packs metadata
    declared_pack_ids = set()
    for pack in manifest["packs"]:
        meta = pack_metadata(pack["dir"])
        pack_id = meta["packId"]
        declared_pack_ids.add(pack_id)
        target_path = f"/data/user/0/{package}/files/packs/{pack_id}/{meta['version']}"
        source = "REPOSITORY" if pack.get("repositoryUrl") else "LOCAL"
        row = conn.execute(
            "SELECT version, name, path, sha256, sizeBytes, source, repositoryUrl, downloadUrl "
            "FROM installed_packs WHERE packId = ?",
            (pack_id,),
        ).fetchone()
        wanted = (
            meta["version"],
            meta["name"],
            target_path,
            meta["sha256"],
            meta["sizeBytes"],
            source,
            pack.get("repositoryUrl"),
            pack.get("downloadUrl"),
        )
        if row is None:
            conn.execute(
                "INSERT INTO installed_packs "
                "(packId, version, name, path, sha256, sizeBytes, source, repositoryUrl, downloadUrl, "
                "fileName, bundleId, installedAt, bundleName, bundleVersion) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, NULL, ?, NULL, NULL)",
                (pack_id, *wanted, now),
            )
            changes.append(f"pack add {pack_id}@{meta['version']}")
        elif row != wanted:
            conn.execute(
                "UPDATE installed_packs SET version = ?, name = ?, path = ?, sha256 = ?, sizeBytes = ?, "
                "source = ?, repositoryUrl = ?, downloadUrl = ?, installedAt = ? WHERE packId = ?",
                (*wanted, now, pack_id),
            )
            changes.append(f"pack update {pack_id}@{meta['version']}")

    if manifest.get("removeUndeclaredPacks"):
        existing_ids = [r[0] for r in conn.execute("SELECT packId FROM installed_packs").fetchall()]
        for pack_id in existing_ids:
            if pack_id not in declared_pack_ids:
                conn.execute("DELETE FROM installed_packs WHERE packId = ?", (pack_id,))
                changes.append(f"pack remove {pack_id}")

    # 3. Contacts, keys, assignments, phone_ringtones
    for contact in contacts:
        display_name = contact["displayName"]
        is_group = 1 if contact.get("isGroup", False) else 0
        group_policy = contact.get("groupPolicy", "GROUP")
        keys = contact.get("keys", [])

        contact_id = None
        for key in keys:
            found = conn.execute(
                "SELECT contactId FROM contact_keys WHERE packageName = ? AND kind = ? AND value = ?",
                (key.get("packageName", ""), key["kind"], key["value"]),
            ).fetchone()
            if found is not None:
                contact_id = found[0]
                break
        if contact_id is None:
            found = conn.execute(
                "SELECT id FROM contacts WHERE displayName = ? ORDER BY id LIMIT 1",
                (display_name,),
            ).fetchone()
            if found is not None:
                contact_id = found[0]

        if contact_id is None:
            cur = conn.execute(
                "INSERT INTO contacts (displayName, isGroup, groupPolicy, androidLookupKey, androidDisplayName, "
                "shuffleSeed, createdAt, updatedAt) VALUES (?, ?, ?, NULL, NULL, ?, ?, ?)",
                (display_name, is_group, group_policy, _deterministic_seed(display_name), now, now),
            )
            contact_id = cur.lastrowid
            changes.append(f"contact add {display_name}")
        else:
            row = conn.execute(
                "SELECT displayName, isGroup, groupPolicy FROM contacts WHERE id = ?",
                (contact_id,),
            ).fetchone()
            if row != (display_name, is_group, group_policy):
                conn.execute(
                    "UPDATE contacts SET displayName = ?, isGroup = ?, groupPolicy = ?, updatedAt = ? WHERE id = ?",
                    (display_name, is_group, group_policy, now, contact_id),
                )
                changes.append(f"contact update {display_name}")

        for key in keys:
            pkg_name = key.get("packageName", "")
            existing_key = conn.execute(
                "SELECT id, displayName FROM contact_keys WHERE contactId = ? AND packageName = ? AND kind = ? AND value = ?",
                (contact_id, pkg_name, key["kind"], key["value"]),
            ).fetchone()
            if existing_key is None:
                conn.execute(
                    "INSERT INTO contact_keys (contactId, packageName, value, kind, displayName, lastSeenAt) "
                    "VALUES (?, ?, ?, ?, ?, NULL)",
                    (contact_id, pkg_name, key["value"], key["kind"], key.get("displayName")),
                )
                changes.append(f"contact key add {display_name} ({key['kind']})")
            elif key.get("displayName") is not None and existing_key[1] != key.get("displayName"):
                conn.execute(
                    "UPDATE contact_keys SET displayName = ? WHERE id = ?",
                    (key.get("displayName"), existing_key[0]),
                )
                changes.append(f"contact key update {display_name} ({key['kind']})")

        voice = contact.get("voice")
        if voice is not None:
            disabled_json = json.dumps(voice.get("disabledClips", []), separators=(",", ":"))
            wanted_voice = (voice["packId"], voice["characterId"], disabled_json, voice.get("hapticOverride"))
            existing_voice = conn.execute(
                "SELECT packId, characterId, disabledClips, hapticOverride FROM assignments WHERE contactId = ?",
                (contact_id,),
            ).fetchone()
            if existing_voice is None:
                conn.execute(
                    "INSERT INTO assignments (contactId, packId, characterId, disabledClips, hapticOverride, updatedAt) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (contact_id, *wanted_voice, now),
                )
                changes.append(f"voice assign {display_name} -> {voice['packId']}:{voice['characterId']}")
            elif existing_voice != wanted_voice:
                conn.execute(
                    "UPDATE assignments SET packId = ?, characterId = ?, disabledClips = ?, hapticOverride = ?, "
                    "updatedAt = ? WHERE contactId = ?",
                    (*wanted_voice, now, contact_id),
                )
                changes.append(f"voice update {display_name} -> {voice['packId']}:{voice['characterId']}")

        ringtone = contact.get("ringtone")
        if ringtone is not None:
            wanted_rt = (
                ringtone.get("packId"),
                ringtone.get("characterId"),
                ringtone.get("mode", "RANDOM"),
                ringtone.get("variant"),
                1 if ringtone.get("followsVoice", True) else 0,
                ringtone.get("rules"),
                ringtone.get("choice", "CHARACTER"),
            )
            existing_rt = conn.execute(
                "SELECT packId, characterId, mode, variant, followsVoice, rules, choice "
                "FROM phone_ringtones WHERE contactId = ?",
                (contact_id,),
            ).fetchone()
            if existing_rt is None:
                conn.execute(
                    "INSERT INTO phone_ringtones "
                    "(contactId, packId, characterId, mode, variant, updatedAt, followsVoice, rules, choice) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        contact_id,
                        wanted_rt[0],
                        wanted_rt[1],
                        wanted_rt[2],
                        wanted_rt[3],
                        now,
                        wanted_rt[4],
                        wanted_rt[5],
                        wanted_rt[6],
                    ),
                )
                changes.append(f"ringtone add {display_name}")
            elif existing_rt != wanted_rt:
                conn.execute(
                    "UPDATE phone_ringtones SET packId = ?, characterId = ?, mode = ?, variant = ?, "
                    "updatedAt = ?, followsVoice = ?, rules = ?, choice = ? WHERE contactId = ?",
                    (
                        wanted_rt[0],
                        wanted_rt[1],
                        wanted_rt[2],
                        wanted_rt[3],
                        now,
                        wanted_rt[4],
                        wanted_rt[5],
                        wanted_rt[6],
                        contact_id,
                    ),
                )
                changes.append(f"ringtone update {display_name}")

    return changes


def datastore_path(manifest):
    return f"/data/data/{manifest['package']}/files/datastore/{manifest['datastore']}.preferences_pb"


def db_path(manifest):
    return f"/data/data/{manifest['package']}/databases/cucuto.db"


def read_device_bytes(device, path):
    if not prefs.exists(device, path):
        return b""
    encoded = deploy.root_shell(device, "base64", path)
    return base64.b64decode("".join(encoded.split()))


def pull_db_to_temp(device, remote_db, tmpdir):
    local_db = Path(tmpdir) / "cucuto.db"
    for suffix in ("", "-wal", "-shm"):
        raw = read_device_bytes(device, remote_db + suffix)
        if raw or suffix == "":
            (Path(tmpdir) / ("cucuto.db" + suffix)).write_bytes(raw)
    return local_db


def push_pack_dir(device, package, uid, pack_dir, pack_id, version):
    target_dir = f"/data/data/{package}/files/packs/{pack_id}/{version}"
    with tempfile.NamedTemporaryFile(suffix=".tar", delete=False) as tf:
        tar_path = Path(tf.name)
    remote_tmp = None
    try:
        with tarfile.open(tar_path, "w") as tar:
            for item in sorted(Path(pack_dir).rglob("*")):
                tar.add(item, arcname=item.relative_to(pack_dir).as_posix())
        remote_tmp = device.shell("mktemp", "-d", "/data/local/tmp/cucuto-pack.XXXXXXXX")
        device.adb("push", str(tar_path), remote_tmp + "/pack.tar")
        deploy.root_shell(
            device,
            "sh",
            "-c",
            f'rm -rf "{target_dir}" && mkdir -p "{target_dir}" && '
            f'tar -xf "{remote_tmp}/pack.tar" -C "{target_dir}" && '
            f'chown -R {uid}:{uid} "/data/data/{package}/files/packs/{pack_id}" && '
            f'chmod -R u+rwX,go-rwx "/data/data/{package}/files/packs/{pack_id}" && '
            f'restorecon -R "/data/data/{package}/files/packs"',
        )
    finally:
        tar_path.unlink(missing_ok=True)
        if remote_tmp is not None:
            device.shell("rm", "-rf", remote_tmp)


def reconcile(device, manifest, extra_contacts, apply):
    package = manifest["package"]
    prefs.require_package(device, package)
    contacts = list(manifest["contacts"]) + list(extra_contacts)

    # 1. DataStore plan
    ds_path = datastore_path(manifest)
    ds_raw = read_device_bytes(device, ds_path)
    ds_changed, ds_merged = datastore.merge(ds_raw, manifest["settings"])

    # 2. DB + pack filesystem plan
    remote_db = db_path(manifest)
    needs_db = bool(manifest["repositories"] or manifest["packs"] or manifest["removeUndeclaredPacks"] or contacts)
    db_changes = []
    pack_syncs = []

    if needs_db:
        if not prefs.exists(device, remote_db):
            raise RuntimeError(f"{remote_db} does not exist yet; open Cucuto once to initialize its database")
        with tempfile.TemporaryDirectory() as tmpdir:
            if apply:
                deploy.root_shell(device, "am", "force-stop", "--user", "0", package)
            local_db = pull_db_to_temp(device, remote_db, tmpdir)
            conn = sqlite3.connect(str(local_db))
            try:
                # Check if pack directories are missing on disk even if DB row exists.
                for pack in manifest["packs"]:
                    meta = pack_metadata(pack["dir"])
                    target_pack_json = f"/data/data/{package}/files/packs/{meta['packId']}/{meta['version']}/pack.json"
                    if not prefs.exists(device, target_pack_json):
                        pack_syncs.append((pack, meta))
                db_changes = reconcile_db(conn, manifest, contacts)
                for pack in manifest["packs"]:
                    meta = pack_metadata(pack["dir"])
                    if any(
                        c.startswith((f"pack add {meta['packId']}@", f"pack update {meta['packId']}@"))
                        for c in db_changes
                    ):
                        if all(p[1]["packId"] != meta["packId"] for p in pack_syncs):
                            pack_syncs.append((pack, meta))
                if not apply:
                    conn.rollback()
                elif db_changes:
                    conn.commit()
                    # Checkpoint WAL cleanly into the main DB file before pushing back.
                    conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
                    conn.close()
                    conn = None
                    uid = prefs.app_uid(device, package)
                    prefs.push(device, remote_db, local_db.read_bytes(), uid, mode="600", dir_mode="700")
                    deploy.root_shell(device, "rm", "-f", remote_db + "-wal", remote_db + "-shm")
            finally:
                if conn is not None:
                    conn.close()

    if not ds_changed and not db_changes and not pack_syncs:
        print(f"Cucuto ({package}): match")
        return 0

    if ds_changed:
        print(f"Cucuto ({package}) datastore: set {', '.join(ds_changed)}")
    for _, meta in pack_syncs:
        print(f"Cucuto ({package}) pack files: sync {meta['packId']}@{meta['version']}")
    for change in db_changes:
        print(f"Cucuto ({package}) db: {change}")

    if not apply:
        return 3

    uid = prefs.app_uid(device, package)
    if not needs_db:
        deploy.root_shell(device, "am", "force-stop", "--user", "0", package)

    if ds_changed:
        prefs.push(device, ds_path, ds_merged, uid, mode="600", dir_mode="700")

    for pack, meta in pack_syncs:
        push_pack_dir(device, package, uid, pack["dir"], meta["packId"], meta["version"])

    # Launch Cucuto once so RoutingPublisher compiles and publishes the routing table to Vector.
    deploy.root_shell(device, "monkey", "-p", package, "-c", "android.intent.category.LAUNCHER", "1")
    return 0


def dump(device, manifest, redact=True):
    package = manifest["package"]
    prefs.require_package(device, package)
    ds_raw = read_device_bytes(device, datastore_path(manifest))
    ds_map = {k: v for k, v, _ in datastore.entries(ds_raw) if k is not None}

    out = {"settings": dict(sorted(ds_map.items())), "repositories": [], "packs": [], "contacts": []}
    remote_db = db_path(manifest)
    if prefs.exists(device, remote_db):
        with tempfile.TemporaryDirectory() as tmpdir:
            local_db = pull_db_to_temp(device, remote_db, tmpdir)
            conn = sqlite3.connect(str(local_db))
            conn.row_factory = sqlite3.Row
            try:
                out["repositories"] = [
                    {
                        "url": r["url"],
                        "name": r["name"],
                        "isDefault": bool(r["isDefault"]),
                        "enabled": bool(r["enabled"]),
                        "authType": r["authType"],
                    }
                    for r in conn.execute("SELECT url, name, isDefault, enabled, authType FROM repositories ORDER BY id")
                ]
                out["packs"] = [
                    {
                        "packId": r["packId"],
                        "version": r["version"],
                        "name": r["name"],
                        "source": r["source"],
                        "repositoryUrl": r["repositoryUrl"],
                    }
                    for r in conn.execute("SELECT packId, version, name, source, repositoryUrl FROM installed_packs ORDER BY packId")
                ]
                for c in conn.execute("SELECT id, displayName, isGroup, groupPolicy FROM contacts ORDER BY id"):
                    keys = [
                        {
                            "packageName": k["packageName"],
                            "kind": k["kind"],
                            "value": "<redacted>" if redact else k["value"],
                        }
                        for k in conn.execute(
                            "SELECT packageName, kind, value FROM contact_keys WHERE contactId = ? ORDER BY id",
                            (c["id"],),
                        )
                    ]
                    a = conn.execute(
                        "SELECT packId, characterId, disabledClips, hapticOverride FROM assignments WHERE contactId = ?",
                        (c["id"],),
                    ).fetchone()
                    rt = conn.execute(
                        "SELECT packId, characterId, mode, variant, followsVoice, rules, choice "
                        "FROM phone_ringtones WHERE contactId = ?",
                        (c["id"],),
                    ).fetchone()
                    out["contacts"].append(
                        {
                            "displayName": f"contact-{c['id']}" if redact else c["displayName"],
                            "isGroup": bool(c["isGroup"]),
                            "groupPolicy": c["groupPolicy"],
                            "keys": keys,
                            "voice": None
                            if a is None
                            else {
                                "packId": a["packId"],
                                "characterId": a["characterId"],
                                "disabledClips": json.loads(a["disabledClips"] or "[]"),
                                "hapticOverride": a["hapticOverride"],
                            },
                            "ringtone": None
                            if rt is None
                            else {
                                "packId": rt["packId"],
                                "characterId": rt["characterId"],
                                "mode": rt["mode"],
                                "variant": rt["variant"],
                                "followsVoice": bool(rt["followsVoice"]),
                                "rules": rt["rules"],
                                "choice": rt["choice"],
                            },
                        }
                    )
            finally:
                conn.close()
    print(json.dumps(out, indent=2))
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
    parser = argparse.ArgumentParser(description="Reconcile Cucuto packs, contacts, and settings over adb + root.")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--serial")
    parser.add_argument("--identity", action="append", default=[])
    parser.add_argument("--contacts-file", help="Optional JSON file of private contacts/assignments to merge.")
    parser.add_argument("--no-redact", action="store_true", help="Include raw contact names/keys in `dump`.")
    parser.add_argument("--check-manifest", action="store_true")
    parser.add_argument("action", nargs="?", choices=("plan", "apply", "dump"))
    args = parser.parse_args(argv)

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    check_manifest(manifest)
    extra_contacts = []
    if args.contacts_file:
        extra_contacts = json.loads(Path(args.contacts_file).read_text(encoding="utf-8"))
        check_contacts(extra_contacts)
    if args.check_manifest:
        return 0
    if not args.action:
        parser.error("action is required unless --check-manifest is set")

    identity = parse_identity(args.identity)
    device = deploy.AdbDevice(args.serial)
    prefs.verify_identity(device, identity)
    deploy.require_root(device)
    if args.action == "dump":
        return dump(device, manifest, redact=not args.no_redact)
    return reconcile(device, manifest, extra_contacts, apply=args.action == "apply")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"cucuto: {exc}", file=sys.stderr)
        raise SystemExit(1)
