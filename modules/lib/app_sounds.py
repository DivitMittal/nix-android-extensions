"""Reconcile per-app Android notification channel sounds over adb + root.

Pushes each declared notification clip to `/storage/emulated/0/Notifications/`,
resolves its MediaStore content URI, and installs a KernelSU/Magisk
`post-fs-data.d` script that updates audible (`importance >= minImportance`)
channels in `/data/system/notification_policy.xml` using Android's built-in
`abx2xml`, `awk`, and `xml2abx` before `system_server` boots.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import time

import deploy
import prefs

BOOT_SCRIPT = "/data/adb/post-fs-data.d/extensions-app-sounds.sh"
PKG_RE = re.compile(r"^[A-Za-z0-9_]+(\.[A-Za-z0-9_]+)+$")


def check_manifest(manifest):
    if set(manifest) != {"groups"}:
        raise ValueError("manifest must have only 'groups'")
    if not isinstance(manifest["groups"], list):
        raise ValueError("groups must be a list")
    seen_pkgs = set()
    for group in manifest["groups"]:
        for key in ("id", "name", "file", "packages", "minImportance"):
            if key not in group:
                raise ValueError(f"group missing {key!r}")
        if not isinstance(group["name"], str) or not group["name"] or "/" in group["name"]:
            raise ValueError(f"bad sound name {group['name']!r}")
        if not Path(group["file"]).is_file():
            raise ValueError(f"sound file does not exist: {group['file']}")
        min_imp = group["minImportance"]
        if type(min_imp) is not int or not (1 <= min_imp <= 5):
            raise ValueError(f"minImportance must be 1..5, got {min_imp!r}")
        if not isinstance(group["packages"], list) or not group["packages"]:
            raise ValueError(f"group {group['id']!r} must list at least one package")
        for pkg in group["packages"]:
            if not isinstance(pkg, str) or not PKG_RE.match(pkg):
                raise ValueError(f"invalid package name {pkg!r}")
            if pkg in seen_pkgs:
                raise ValueError(f"package {pkg!r} appears in more than one appNotificationSounds group")
            seen_pkgs.add(pkg)


def render_boot_script(rules):
    """Build the POSIX sh + awk script for `/data/adb/post-fs-data.d/extensions-app-sounds.sh`.

    `rules` is a list of `(package, min_importance, media_uri)` tuples.
    """
    if not rules:
        return ""
    assignments = []
    for pkg, min_imp, uri in sorted(rules):
        assignments.append(f'  target_uri["{pkg}"] = "{uri}"')
        assignments.append(f'  target_imp["{pkg}"] = {min_imp}')
    init_block = "\n".join(assignments)
    return f"""#!/system/bin/sh
# Managed by nix-android-extensions (extensions.sounds.appNotificationSounds). Do not edit.
POLICY="/data/system/notification_policy.xml"
[ -f "$POLICY" ] || exit 0
command -v abx2xml >/dev/null 2>&1 || exit 0
command -v xml2abx >/dev/null 2>&1 || exit 0
command -v awk >/dev/null 2>&1 || exit 0

TMP_IN="/data/local/tmp/ext-notif-in.xml"
TMP_OUT="/data/local/tmp/ext-notif-out.xml"
TMP_ABX="/data/local/tmp/ext-notif-out.abx"
trap 'rm -f "$TMP_IN" "$TMP_OUT" "$TMP_ABX"' EXIT

abx2xml "$POLICY" "$TMP_IN" || exit 0

awk '
BEGIN {{
{init_block}
  cur_pkg = ""
}}
/<package[[:space:]]/ {{
  cur_pkg = ""
  if (match($0, /name="[^"]+"/)) {{
    cur_pkg = substr($0, RSTART + 6, RLENGTH - 7)
  }}
}}
/<\\/package>/ {{
  cur_pkg = ""
}}
/<channel[[:space:]]/ && (cur_pkg in target_uri) {{
  imp = -1
  if (match($0, /importance="[0-9]+"/)) {{
    imp = substr($0, RSTART + 12, RLENGTH - 13) + 0
  }}
  if (imp >= target_imp[cur_pkg] && index($0, "deleted=\\"true\\"") == 0) {{
    uri = target_uri[cur_pkg]
    if (match($0, /sound="[^"]*"/)) {{
      $0 = substr($0, 1, RSTART - 1) "sound=\\"" uri "\\"" substr($0, RSTART + RLENGTH)
    }} else {{
      sub(/\\/>$/, " sound=\\"" uri "\\" />")
    }}
  }}
}}
{{ print }}
' "$TMP_IN" > "$TMP_OUT" || exit 0

cmp -s "$TMP_IN" "$TMP_OUT" && exit 0
xml2abx "$TMP_OUT" "$TMP_ABX" || exit 0
[ -s "$TMP_ABX" ] || exit 0
cp "$TMP_ABX" "$POLICY.new" || exit 0
chown system:system "$POLICY.new"
chmod 600 "$POLICY.new"
mv "$POLICY.new" "$POLICY"
restorecon "$POLICY" 2>/dev/null || true
"""


def media_uri(device, path, scan=True):
    for attempt in range(1, 21):
        out = device.shell(
            "content",
            "query",
            "--uri",
            "content://media/external/audio/media",
            "--projection",
            "_id",
            "--where",
            f"_data='{path}'",
        )
        m = re.search(r"_id=(\d+)", out)
        if m:
            return f"content://media/external_primary/audio/media/{m.group(1)}"
        if not scan:
            return None
        if attempt == 1:
            device.shell(
                "am",
                "broadcast",
                "-a",
                "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
                "-d",
                f"file://{path}",
            )
        time.sleep(0.5)
    raise RuntimeError(f"MediaStore never indexed {path}")


def reconcile(device, manifest, apply):
    pending = False
    rules = []

    for group in manifest["groups"]:
        local = Path(group["file"])
        want_sha = hashlib.sha256(local.read_bytes()).hexdigest()
        remote_path = f"/storage/emulated/0/Notifications/{group['name']}.flac"
        have_out = device.shell("sh", "-c", f"sha256sum '{remote_path}' 2>/dev/null || true")
        have_sha = have_out.split()[0] if have_out.split() else ""
        if have_sha != want_sha:
            pending = True
            print(f"app-sounds ({group['id']}): push {remote_path}")
            if apply:
                device.shell("mkdir", "-p", "/storage/emulated/0/Notifications")
                device.adb("push", str(local), remote_path)
        uri = media_uri(device, remote_path, scan=apply)
        if uri is None:
            pending = True
            print(f"app-sounds ({group['id']}): would index {remote_path} and assign {len(group['packages'])} packages")
            continue
        for pkg in group["packages"]:
            rules.append((pkg, group["minImportance"], uri))

    if len(rules) == sum(len(g["packages"]) for g in manifest["groups"]):
        want_script = render_boot_script(rules).encode("utf-8")
        have_script = prefs.read_raw(device, BOOT_SCRIPT)
        if have_script.rstrip(b"\r\n") != want_script.rstrip(b"\r\n"):
            pending = True
            print(f"app-sounds: update {BOOT_SCRIPT} ({len(rules)} packages; reboot to apply)")
            if apply:
                prefs.push(device, BOOT_SCRIPT, want_script, "0", mode="755", dir_mode="755")

    if not pending:
        print("app-sounds: match")
        return 0
    return 0 if apply else 3


def parse_identity(items):
    identity = {}
    for item in items:
        key, sep, value = item.partition("=")
        if not sep or not key:
            raise ValueError(f"bad --identity {item!r}; expected KEY=VALUE")
        identity[key] = value
    return identity


def main(argv=None):
    parser = argparse.ArgumentParser(description="Reconcile per-app notification channel sounds over adb + root.")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--serial")
    parser.add_argument("--identity", action="append", default=[])
    parser.add_argument("--check-manifest", action="store_true")
    parser.add_argument("action", nargs="?", choices=("plan", "apply"))
    args = parser.parse_args(argv)

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    check_manifest(manifest)
    if args.check_manifest:
        return 0
    if not args.action:
        parser.error("action is required unless --check-manifest is set")

    identity = parse_identity(args.identity)
    device = deploy.AdbDevice(args.serial)
    prefs.verify_identity(device, identity)
    deploy.require_root(device)
    return reconcile(device, manifest, apply=args.action == "apply")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"app-sounds: {exc}", file=sys.stderr)
        raise SystemExit(1)
