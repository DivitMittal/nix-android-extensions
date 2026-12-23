"""Merge declared settings into a Vector module's preferences over adb + root.

WaEnhancer and InstaEclipse keep their switches in one SharedPreferences file.
Telgami does not: its hooks read a LibXposed remote store named "features",
which Vector keeps as Java-serialized rows in its module database. Either way
declared keys are merged. Keys the app wrote and this manifest does not mention
are kept, and dropping a key here does not turn it off on the phone.
"""

import argparse
from contextlib import closing
import base64
import json
from pathlib import Path
import sqlite3
import struct
import sys
import tempfile

import datastore
import deploy
import prefs

STORES = {
    "waenhancer": {
        "package": "com.wmods.wppenhacer",
        "file": "com.wmods.wppenhacer_preferences.xml",
        # Keys from app:key in res/xml at the pinned 1.6.9 tag, limited to the
        # privacy switches the Xposed hooks read. The live Ghost Mode,
        # Freeze Last Seen and Do Not Disturb toggles are written by the
        # WhatsApp menu into WhatsApp's own WaGlobal prefs, which this does
        # not touch. `ghostmode` here only keeps that menu item available.
        "settings": {
            "ghostmode": True,
            "freezelastseen": False,
            "hideread": False,
            "hideaudioseen": False,
            "hideonceseen": False,
            "hideread_group": False,
            "hidestatusview": False,
            "hidereceipt": False,
            "hidereceipt_unknown": False,
            "ghostmode_t": False,
            "ghostmode_r": False,
            "viewonce": False,
            "lockedchats_enhancer": False,
        },
    },
    "instaeclipse": {
        "package": "ps.reso.instaeclipse",
        "file": "instaeclipse_prefs.xml",
        # Booleans saved and loaded by SettingsManager at the pinned 0.8.2 build,
        # limited to switches whose effect is hiding or blocking rather than
        # changing what the app shows. Strings, paths and per-chat lists are not
        # managed: a wrong type or a guessed list would clobber the app's data.
        "settings": {
            "isGhostModeEnabled": False,
            "isGhostSeen": False,
            "isGhostTyping": False,
            "isGhostScreenshot": False,
            "isGhostViewOnce": False,
            "isGhostStory": False,
            "isGhostLive": False,
            "allowScreenshots": False,
            "keepEphemeralMessages": False,
            "permanentViewMode": False,
            "keepUnsentMessages": False,
            "keepUnsentInChat": False,
            "keepEditHistory": False,
            "disableStoryFlipping": False,
            "disableSearchHistory": False,
            "spoofLastSeen": False,
            "isAdBlockEnabled": False,
            "isAnalyticsBlocked": False,
            "disableTrackingLinks": False,
            "hideSuggestionsInFeed": False,
            "hideThreadsSuggestions": False,
            "hideLikedPosts": False,
            "hideCommunityNotes": False,
            "followingOnlyFeed": False,
            "hidePlusUpsells": False,
            "disableStories": False,
            "disableFeed": False,
            "disableReels": False,
            "disableReelsExceptDM": False,
            "disableExplore": False,
            "disableComments": False,
            "removeMetaAI": False,
            "disableVideoAutoPlay": False,
            "disableDoubleTapLike": False,
            "disableDiscoverPeople": False,
            "disableRepost": False,
            "hideNotesTray": False,
            "hideDmSuggestions": False,
            "hideInstants": False,
            "hideDmBlend": False,
            "hideThreadsButton": False,
            "hideShareCreateGroup": False,
            "hideSpecificChats": False,
            "showHideChatButton": False,
            "showDeletedMessagesButton": False,
            "readReceiptChats": False,
            "openLinksExternally": False,
            "confirmCalls": False,
            "confirmLikes": False,
            "confirmFollows": False,
            "confirmFeedRefresh": False,
            "likeUndo": False,
            "exactTimestamps": False,
            "expandCaptions": False,
            "enablePhotoZoom": False,
            "enableCopyComment": False,
            "enableCaptionCopy": False,
            "showFollowerToast": False,
            "showFeatureToasts": False,
            "enableStoryMentions": False,
            "jumpToFirstMessage": False,
            "translateMessages": False,
            "bulkUnsend": False,
            "chatExport": False,
            "profileFollowsYouLabel": False,
            "hideTabHome": False,
            "hideTabReels": False,
            "hideTabCreate": False,
            "hideTabMessages": False,
            "hideTabActivity": False,
            "hideTabProfile": False,
            "backLeavesHome": False,
        },
    },
    "telgami": {
        "package": "com.aoya.telegami",
        "file": "vector:features",
        # Booleans written by FeaturesFragment.SettingsPreferenceDataStore at the
        # pinned 3.3.4 build. The UI key is camelCase; the stored key is the
        # PascalCase toPascalCase() returns, which is what Config.isFeatureEnabled
        # reads inside Telegram. Ints (ShowDeletedIn, BoostDownload, the clear
        # counters) are not managed.
        "settings": {
            "HideOnlineStatus": False,
            "HideTyping": False,
            "HideStoryViewStatus": False,
            "HideSeenPrivateChat": False,
            "HideSeenChannel": False,
            "MarkMessagesDeleted": False,
            "MarkMessagesEdited": False,
            "PreventSecretMediaDeletion": False,
            "AllowSaveVideos": False,
            "UnlockChannelFeatures": False,
            "FakePremium": False,
            "DisableAds": False,
        },
    },
    # DataStore Preferences at the 1.97.0 source (qpst4/XGesture). Only the
    # service and edge-enable switches are managed: gesture_rules and trigger
    # handles are encoded string-sets whose bodies include action codecs this
    # does not reconstruct.
    "xgesture": {
        "package": "com.slideindex.app",
        "file": "datastore:slide_index_settings",
        "settings": {
            "service_enabled": True,
            "left_edge_enabled": True,
            "right_edge_enabled": True,
        },
    },
    # SharedPreferences "blackout" at xUmutKx/BlackOut. ModuleCore reads these
    # from XSharedPreferences / remote prefs. Per-app string-sets (fd_apps,
    # smart_apps, …) and the backup URI are not managed: a guessed package list
    # would clobber the app's selection.
    "blackout": {
        "package": "com.umutk.blackout",
        "file": "blackout.xml",
        "settings": {
            "lsp_on": True,
            "web_black": True,
            "amo_soft": False,
            "hook_test": False,
            "fdsys_on": False,
            "ly_on": False,
            "ly_protect": True,
            "pg_on": False,
            "pg_hue": True,
            "glob_pure": False,
            "sysdark_on": False,
            "inv_on": False,
        },
    },
    # SharedPreferences "settings" (Prefs.FILE) at rushiranpise/aa-next 1.2.0.
    # Boolean switches only. Strings (flags, pinned_apps, URLs) and ints
    # (phone_app_scale, notification_timeout) are not managed.
    "aanext": {
        "package": "io.github.rushiranpise.aanext",
        "file": "settings.xml",
        "settings": {
            "no_lockouts": True,
            "no_forced_apps": True,
            "any_car_app": True,
            "any_app_launcher": True,
            "start_on_launcher": True,
            "recents": True,
            "hide_news_weather": True,
            "mute_notifications": False,
            "no_telemetry": True,
            "lighter": False,
            "custom_tile": False,
            "microg": False,
        },
    },
    # DataStore Preferences named "settings" (preferencesDataStoreFile) at
    # mauriciabad/cucuto 1.0.1. RoutingSettings.ENABLED is routing_enabled.
    # The published routing table is rebuilt by the app from this switch.
    "cucuto": {
        "package": "app.mauri.cucuto",
        "file": "datastore:settings",
        "settings": {
            "routing_enabled": True,
        },
    },
    # Freeform LibXposed remote-preference modules in Vector's modules_config.db.
    "onextbox": {
        "package": "com.mi.onextbox",
        "file": "vector:lsp_features",
        "freeform": True,
        "settings": {},
    },
    "rex": {
        "package": "one.dot.rex",
        "file": "vector:rex_config",
        "freeform": True,
        "settings": {},
    },
    "cleanshare": {
        "package": "eu.hxreborn.cleanshare",
        "file": "vector:cleanshare",
        "freeform": True,
        "settings": {},
    },
    "amznkiller": {
        "package": "eu.hxreborn.amznkiller",
        "file": "vector:amznkiller",
        "freeform": True,
        "settings": {},
    },
    "eta": {
        "package": "io.github.mangi.eta",
        "file": "vector:eta_prefs",
        "freeform": True,
        "settings": {},
    },
    "inxlocker": {
        "package": "io.github.chimio.inxlocker",
        "file": "vector:selected_installer_package",
        "freeform": True,
        "settings": {},
    },
}

MIRROR_PACKAGES = {
    STORES["waenhancer"]["package"],
    STORES["blackout"]["package"],
}


def setting_kind(value):
    if isinstance(value, bool):
        return bool
    if isinstance(value, int):
        return int
    if isinstance(value, float):
        return float
    if isinstance(value, str):
        return str
    if isinstance(value, list):
        return list
    raise ValueError(f"unsupported setting type {type(value).__name__}")


def check_value(key, value, expected):
    if setting_kind(expected) is list:
        if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
            raise ValueError(f"{key} must be a list of strings")
        return
    if type(value) is not type(expected):
        raise ValueError(f"{key} must be a {type(expected).__name__}")


def check_manifest(manifest):
    if set(manifest) != {"package", "file", "settings"}:
        raise ValueError("manifest keys differ")
    store = next((item for item in STORES.values() if item["package"] == manifest["package"]), None)
    if store is None:
        raise ValueError(f"unknown module package {manifest['package']!r}")
    if manifest["file"] != store["file"]:
        raise ValueError(f"prefs file for {manifest['package']} must be {store['file']}")
    if not store.get("freeform"):
        unknown = set(manifest["settings"]) - set(store["settings"])
        if unknown:
            raise ValueError(f"unknown settings {sorted(unknown)}")
    for key, value in manifest["settings"].items():
        if not store.get("freeform"):
            check_value(key, value, store["settings"][key])
        else:
            setting_kind(value)
        if datastore_name(manifest) is None and vector_group(manifest) is None:
            prefs.element(key, value)
        elif datastore_name(manifest) is not None:
            datastore.encode_value(value)
        elif vector_group(manifest) is not None:
            java_encode(value)


def datastore_name(manifest):
    marker, _, name = manifest["file"].partition(":")
    if marker != "datastore":
        return None
    if not name.replace("_", "").isalnum():
        raise ValueError(f"bad DataStore name {name!r}")
    return name


def prefs_path(manifest):
    name = datastore_name(manifest)
    if name is not None:
        return f"/data/data/{manifest['package']}/files/datastore/{name}.preferences_pb"
    return f"/data/data/{manifest['package']}/shared_prefs/{manifest['file']}"


# Java ObjectOutputStream prefixes for Vector's modules_config.db `configs.data`.
_JAVA_BOOLEAN = bytes.fromhex(
    "aced0005737200116a6176612e6c616e672e426f6f6c65616e"
    "cd207280d59cfaee0200015a000576616c75657870"
)
_JAVA_INT = bytes.fromhex(
    "aced0005737200116a6176612e6c616e672e496e7465676572"
    "12e2a0a4f781873802000149000576616c756578720010"
    "6a6176612e6c616e672e4e756d62657286ac951d0b94e08b0200007870"
)
_JAVA_LONG = bytes.fromhex(
    "aced00057372000e6a6176612e6c616e672e4c6f6e67"
    "3b8be490cc8f23df0200014a000576616c756578720010"
    "6a6176612e6c616e672e4e756d62657286ac951d0b94e08b0200007870"
)
_JAVA_FLOAT = bytes.fromhex(
    "aced00057372000f6a6176612e6c616e672e466c6f6174"
    "daedc9a2db3cf0ec02000146000576616c756578720010"
    "6a6176612e6c616e672e4e756d62657286ac951d0b94e08b0200007870"
)
_JAVA_HASHSET = bytes.fromhex(
    "aced0005737200116a6176612e7574696c2e48617368536574"
    "ba44859596b8b7340300007870770c"
)
_JAVA_LINKED_HASHSET = bytes.fromhex(
    "aced0005737200176a6176612e7574696c2e4c696e6b656448617368536574"
    "d86cd75a95dd2a1e020000787200116a6176612e7574696c2e48617368536574"
    "ba44859596b8b7340300007870770c"
)
VECTOR_DB = "/data/adb/lspd/config/modules_config.db"


def java_boolean(value):
    return _JAVA_BOOLEAN + bytes([1 if value else 0])


def read_boolean(blob):
    if blob is None or not blob.startswith(_JAVA_BOOLEAN) or len(blob) != len(_JAVA_BOOLEAN) + 1:
        return None
    return bool(blob[-1])


def java_encode(value):
    if isinstance(value, bool):
        return java_boolean(value)
    if isinstance(value, int):
        if -2**31 <= value <= 2**31 - 1:
            return _JAVA_INT + struct.pack(">i", value)
        return _JAVA_LONG + struct.pack(">q", value)
    if isinstance(value, float):
        return _JAVA_FLOAT + struct.pack(">f", value)
    if isinstance(value, str):
        raw = value.encode("utf-8")
        if len(raw) > 0xFFFF:
            raise ValueError("string too long for Java TC_STRING")
        return b"\xac\xed\x00\x05\x74" + struct.pack(">H", len(raw)) + raw
    if isinstance(value, list):
        if any(not isinstance(item, str) for item in value):
            raise ValueError("string set values must be strings")
        items = list(dict.fromkeys(value))
        cap = max(16, len(items) * 2)
        out = bytearray(_JAVA_HASHSET)
        out += struct.pack(">IfI", cap, 0.75, len(items))
        for item in items:
            raw = item.encode("utf-8")
            out += b"\x74" + struct.pack(">H", len(raw)) + raw
        out += b"\x78"
        return bytes(out)
    raise ValueError(f"unsupported Vector remote pref type {type(value).__name__}")


def _decode_set_body(blob, pos):
    if len(blob) < pos + 13:
        return None
    _, _, count = struct.unpack(">IfI", blob[pos : pos + 12])
    pos += 12
    items = []
    for _ in range(count):
        if pos + 3 > len(blob) or blob[pos] != 0x74:
            return None
        n = struct.unpack(">H", blob[pos + 1 : pos + 3])[0]
        if pos + 3 + n > len(blob):
            return None
        items.append(blob[pos + 3 : pos + 3 + n].decode("utf-8"))
        pos += 3 + n
    return items


def java_decode(blob):
    if blob is None:
        return None
    if blob.startswith(_JAVA_BOOLEAN) and len(blob) == len(_JAVA_BOOLEAN) + 1:
        return bool(blob[-1])
    if blob.startswith(_JAVA_INT) and len(blob) == len(_JAVA_INT) + 4:
        return struct.unpack(">i", blob[-4:])[0]
    if blob.startswith(_JAVA_LONG) and len(blob) == len(_JAVA_LONG) + 8:
        return struct.unpack(">q", blob[-8:])[0]
    if blob.startswith(_JAVA_FLOAT) and len(blob) == len(_JAVA_FLOAT) + 4:
        return struct.unpack(">f", blob[-4:])[0]
    if blob.startswith(b"\xac\xed\x00\x05\x74") and len(blob) >= 7:
        n = struct.unpack(">H", blob[5:7])[0]
        if len(blob) == 7 + n:
            return blob[7:].decode("utf-8")
    if blob.startswith(_JAVA_HASHSET):
        return _decode_set_body(blob, len(_JAVA_HASHSET))
    if blob.startswith(_JAVA_LINKED_HASHSET):
        return _decode_set_body(blob, len(_JAVA_LINKED_HASHSET))
    return None


def _same_vector_value(current, wanted):
    if isinstance(wanted, bool):
        return isinstance(current, bool) and current is wanted
    if isinstance(wanted, int):
        return isinstance(current, int) and not isinstance(current, bool) and current == wanted
    if isinstance(wanted, float):
        return isinstance(current, float) and current == wanted
    if isinstance(wanted, str):
        return isinstance(current, str) and current == wanted
    if isinstance(wanted, list):
        return isinstance(current, list) and set(current) == set(wanted)
    return False


def vector_group(manifest):
    marker, _, group = manifest["file"].partition(":")
    if marker != "vector":
        return None
    if not group.isidentifier():
        raise ValueError(f"bad remote prefs group {group!r}")
    return group


def pull_database(device):
    if not prefs.exists(device, VECTOR_DB):
        raise RuntimeError(f"{VECTOR_DB} is missing; Vector is not set up on this phone")
    # Copied aside first: the daemon holds the live file open, and adb pull of a
    # root-only path fails outright.
    copy = "/data/local/tmp/vector-modules_config.db"
    deploy.root_shell(device, "cp", VECTOR_DB, copy)
    deploy.root_shell(device, "chmod", "644", copy)
    local = Path(tempfile.mkdtemp()) / "modules_config.db"
    device.adb("pull", copy, str(local))
    device.shell("rm", "-f", copy)
    return local


def vector_read(db_path, package, group):
    # This is a static copy. Opening a WAL-mode database normally creates
    # -wal and -shm files that prevent removal of the temporary directory.
    uri = db_path.resolve().as_uri() + "?immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        rows = db.execute(
            'SELECT "key", data FROM configs WHERE module_pkg_name = ? AND user_id = ? AND "group" = ?',
            (package, "0", group),
        ).fetchall()
    return {key: java_decode(blob) for key, blob in rows}


def sql_text(value):
    """A SQLite string literal. Keys such as NexFusion's `bundle/Patch name` can hold quotes."""
    if "\0" in value:
        raise ValueError("NUL in a remote preference name")
    return "'" + value.replace("'", "''") + "'"


def vector_write(device, package, group, values):
    """Update only the declared rows, on the phone, so a pull-and-replace cannot
    overwrite a change the daemon made after the copy was taken."""
    statements = [
        "PRAGMA foreign_keys = ON;",
        "INSERT OR IGNORE INTO modules (module_pkg_name, apk_path, enabled) "
        f"VALUES ({sql_text(package)}, '', 1);",
    ]
    for key, value in values.items():
        blob = "X'" + java_encode(value).hex() + "'"
        statements.append(
            'INSERT INTO configs (module_pkg_name, user_id, "group", "key", data) '
            f"VALUES ({sql_text(package)}, 0, {sql_text(group)}, {sql_text(key)}, {blob}) "
            'ON CONFLICT (module_pkg_name, user_id, "group", "key") DO UPDATE SET data = excluded.data;'
        )
    script = "BEGIN;\n" + "\n".join(statements) + "\nCOMMIT;"
    local = Path(tempfile.mkdtemp()) / "configs.sql"
    local.write_text(script)
    remote = "/data/local/tmp/vector-configs.sql"
    try:
        device.adb("push", str(local), remote)
        deploy.root_shell(device, "sqlite3", VECTOR_DB, f".read {remote}")
    finally:
        local.unlink()
        local.parent.rmdir()
        device.shell("rm", "-f", remote)


def reconcile_vector(device, manifest, apply):
    package = manifest["package"]
    group = vector_group(manifest)
    local = pull_database(device)
    try:
        current = vector_read(local, package, group)
        changed = [
            key
            for key, value in manifest["settings"].items()
            if not _same_vector_value(current.get(key), value)
        ]
        for key in changed:
            print(f"{package} {group}: {key}")
        if not changed:
            print(f"{package}: matches")
            return 0
        if not apply:
            return 3
        vector_write(device, package, group, manifest["settings"])
        written = pull_database(device)
        try:
            verified = vector_read(written, package, group)
        finally:
            written.unlink()
            written.parent.rmdir()
        if any(
            not _same_vector_value(verified.get(key), value)
            for key, value in manifest["settings"].items()
        ):
            raise RuntimeError(f"{package} preferences did not match after writing")
    finally:
        local.unlink()
        local.parent.rmdir()
    # Telegram read the store when it started. A running copy keeps the old values.
    if package == "com.aoya.telegami":
        device.shell("am", "force-stop", "org.telegram.messenger.web")
    print(f"{package}: verified")
    return 0


def read_store(device, path):
    if not prefs.exists(device, path):
        return b""
    return base64.b64decode(deploy.root_shell(device, "base64", path))


def reconcile_datastore(device, manifest, apply):
    package = manifest["package"]
    path = prefs_path(manifest)
    original = read_store(device, path)
    changed, merged = datastore.merge(original, manifest["settings"])
    for key in changed:
        print(f"{package} pref: {key}")
    if not changed:
        print(f"{package}: matches")
        return 0
    if not apply:
        return 3
    device.shell("am", "force-stop", package)
    original = read_store(device, path)
    _, expected = datastore.merge(original, manifest["settings"])
    uid = prefs.app_uid(device, package)
    pending = path + ".infra-nixcfg"
    try:
        prefs.push(device, pending, expected, uid, mode="600", dir_mode="700")
        deploy.root_shell(device, "mv", "-f", pending, path)
        if datastore.merge(read_store(device, path), manifest["settings"])[0]:
            raise RuntimeError(f"{package} preferences did not match after writing")
    finally:
        if prefs.exists(device, pending):
            deploy.root_shell(device, "rm", "-f", pending)
    print(f"{package}: verified")
    return 0


def reconcile(device, manifest, apply):
    if vector_group(manifest) is not None:
        return reconcile_vector(device, manifest, apply)
    if datastore_name(manifest) is not None:
        return reconcile_datastore(device, manifest, apply)
    package = manifest["package"]
    path = prefs_path(manifest)
    changed, merged = prefs.merge(prefs.read(device, path), manifest["settings"])
    for key in changed:
        print(f"{package} pref: {key}")
    if not changed:
        print(f"{package}: matches")
        return 0
    if not apply:
        return 3
    device.shell("am", "force-stop", package)
    prefs.push(device, path, prefs.serialize(merged), prefs.app_uid(device, package))
    # WaEnhancer and BlackOut mirror this file into the LibXposed store from
    # their own process. Nothing re-reads the file until that process starts.
    if package in MIRROR_PACKAGES:
        device.shell("monkey", "-p", package, "-c", "android.intent.category.LAUNCHER", "1")
    if prefs.merge(prefs.read(device, path), manifest["settings"])[0]:
        raise RuntimeError(f"{package} preferences did not match after writing")
    print(f"{package}: verified")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--identity", action="append", default=[], metavar="PROP=VALUE")
    parser.add_argument("--serial")
    parser.add_argument("--check-manifest", action="store_true")
    parser.add_argument("command", choices=("plan", "apply"), nargs="?", default="plan")
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    check_manifest(manifest)
    if args.check_manifest:
        return 0
    if not args.serial:
        parser.error("--serial is required")
    device = deploy.AdbDevice(args.serial)
    prefs.verify_identity(device, dict(item.split("=", 1) for item in args.identity))
    deploy.require_root(device)
    prefs.require_package(device, manifest["package"])
    return reconcile(device, manifest, args.command == "apply")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ValueError) as error:
        sys.exit(f"error: {error}")
