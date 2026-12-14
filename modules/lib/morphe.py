"""Plan or apply Morphe-patched apps: stock install + root bind mount of the patched base.apk.

For each declared app the phone must have the exact stock version the patch was
built from (the mounted base.apk has to match the installed splits). The
patched APK lives in /data/adb/morphe/<package>.apk, is bind-mounted over the
installed base.apk in init's mount namespace, and a KernelSU profile keeps the
mount visible to the app (kernel_umount would otherwise drop it). A service.d
script repeats the mounts after every boot, since /data/app paths change on
each reinstall and mounts don't survive reboots.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import zipfile

import deploy  # ../keyboard/deploy.py

STORE = "/data/adb/morphe"
SCRIPT = "/data/adb/service.d/morphe-mount.sh"
PACKAGE = re.compile(r"[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+")
APK_CONTEXT = "u:object_r:apk_data_file:s0"

# Mounted from service.d once boot completes; waits for pm so the paths exist.
SCRIPT_BODY = """#!/system/bin/sh
# Managed by nix-android-extensions (extensions.morphe). Do not edit.
until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
sleep 5
for apk in {store}/*.apk; do
  [ -f "$apk" ] || continue
  pkg=$(basename "$apk" .apk)
  base=$(pm path "$pkg" | grep '/base.apk$' | head -n 1 | cut -d: -f2)
  [ -n "$base" ] || continue
  want=$(cat "{store}/$pkg.version" 2>/dev/null)
  have=$(dumpsys package "$pkg" | grep -m1 versionName= | cut -d= -f2)
  [ "$want" = "$have" ] || continue
  grep -q " $base " /proc/self/mountinfo && umount -l "$base"
  chcon {context} "$apk"
  mount -o bind "$apk" "$base"
  am force-stop "$pkg"
done
"""


def mount_script():
    return SCRIPT_BODY.format(store=STORE, context=APK_CONTEXT)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_manifest(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    apps = data.get("apps")
    if not isinstance(apps, dict):
        raise ValueError("manifest needs an `apps` object")
    for package, app in apps.items():
        if not PACKAGE.fullmatch(package):
            raise ValueError(f"invalid package name: {package!r}")
        if set(app) != {"version", "stockFormat", "dir"}:
            raise ValueError(f"{package}: unexpected manifest fields {sorted(app)}")
    return apps


def stock_apks(app, directory):
    """Return the stock APK files to install, extracting split bundles to `directory`."""
    stock = Path(app["dir"]) / f"stock.{app['stockFormat']}"
    if app["stockFormat"] == "apk":
        return [stock]
    with zipfile.ZipFile(stock) as archive:
        names = [n for n in archive.namelist() if n.endswith(".apk") and "/" not in n]
        archive.extractall(directory, names)
    # The XAPK base is named after the package; APKM's is base.apk. Either way
    # `install-multiple` takes every split at once.
    return sorted(Path(directory) / n for n in names)


def installed(device, package):
    out = device.shell("dumpsys", "package", package)
    match = re.search(r"versionName=(\S+)", out)
    return match.group(1) if match else None


def base_path(device, package):
    for line in device.shell("pm", "path", package).splitlines():
        if line.endswith("/base.apk"):
            return line.removeprefix("package:")
    return None


def mounted_digest(device, base):
    # sha256 of what the app sees at `base`, read inside init's namespace.
    out = deploy.root_shell(device, "sh", "-c", f"nsenter -t 1 -m -- sha256sum {shlex.quote(base)} 2>/dev/null || sha256sum {shlex.quote(base)}")
    return out.split()[0] if out else None


def stored_digest(device, package):
    out = deploy.root_shell(device, "sh", "-c", f"sha256sum {STORE}/{package}.apk 2>/dev/null || true")
    return out.split()[0] if out else None


def profile(device, package):
    return json.loads(deploy.root_shell(device, "ksud", "profile", "get", package))


def keeps_mounts(data):
    non_root = data.get("non_root") or {}
    return data.get("allow_su") or (data.get("stored") and non_root.get("use_default") is False and non_root.get("umount_modules") is False)


def set_keep_mounts(device, data):
    updated = {k: v for k, v in data.items() if k != "root"}
    updated.update(stored=True, allow_su=False, non_root={"use_default": False, "umount_modules": False})
    with tempfile.TemporaryDirectory(prefix="morphe-") as directory:
        local = Path(directory) / "profile.json"
        local.write_text(json.dumps(updated), encoding="utf-8")
        remote = f"/data/local/tmp/morphe-profile-{data['key']}.json"
        device.adb("push", str(local), remote)
    try:
        deploy.root_shell(device, "ksud", "profile", "set", remote)
    finally:
        deploy.root_shell(device, "rm", "-f", remote)


def has_ksud(device):
    return deploy.root_shell(device, "sh", "-c", "command -v ksud || true") != ""


def push_root(device, local, remote, mode="644", context=None):
    staging = f"/data/local/tmp/morphe-{Path(remote).name}"
    device.adb("push", str(local), staging)
    chcon = f"; chcon {context} {shlex.quote(remote)}" if context else ""
    deploy.root_shell(device, "sh", "-c", (
        f"set -e; mkdir -p {shlex.quote(str(Path(remote).parent))}; cat {staging} > {shlex.quote(remote)}; "
        f"rm -f {staging}; chmod {mode} {shlex.quote(remote)}{chcon}"
    ))


def install_stock(device, package, app):
    with tempfile.TemporaryDirectory(prefix="morphe-stock-") as directory:
        apks = stock_apks(app, directory)
        # -r keeps data; -d allows moving back to the pinned version.
        device.adb("install-multiple", "-r", "-d", *map(str, apks))
    have = installed(device, package)
    if have != app["version"]:
        raise RuntimeError(f"{package}: installed {have!r} after install, expected {app['version']!r}")


def mount(device, package, base):
    remote = f"{STORE}/{package}.apk"
    deploy.root_shell(device, "sh", "-c", (
        f"set -e; chcon {APK_CONTEXT} {remote}; "
        f"nsenter -t 1 -m -- sh -c 'grep -q \" {base} \" /proc/self/mountinfo && umount -l {base}; mount -o bind {remote} {base}'; "
        f"am force-stop {package}"
    ))


def unmount(device, package):
    base = base_path(device, package)
    script = f"rm -f {STORE}/{package}.apk {STORE}/{package}.version"
    if base:
        script = f"nsenter -t 1 -m -- sh -c 'grep -q \" {base} \" /proc/self/mountinfo && umount -l {base} || true'; am force-stop {package}; " + script
    deploy.root_shell(device, "sh", "-c", script)


def reconcile_app(device, package, app, apply, ksu):
    pending = False
    patched = Path(app["dir"]) / "base.apk"
    want_digest = sha256(patched)

    have = installed(device, package)
    if have != app["version"]:
        pending = True
        print(f"{package}: install stock {app['version']} (have {have or 'none'})")
        if not apply:
            return pending
        install_stock(device, package, app)

    if stored_digest(device, package) != want_digest:
        pending = True
        print(f"{package}: store patched {app['version']}")
        if apply:
            push_root(device, patched, f"{STORE}/{package}.apk", context=APK_CONTEXT)
            with tempfile.TemporaryDirectory(prefix="morphe-") as directory:
                version = Path(directory) / f"{package}.version"
                version.write_text(app["version"], encoding="utf-8")
                push_root(device, version, f"{STORE}/{package}.version")

    if ksu:
        data = profile(device, package)
        if not keeps_mounts(data):
            pending = True
            print(f"{package}: keep module mounts in its KernelSU profile")
            if apply:
                set_keep_mounts(device, data)

    base = base_path(device, package)
    if base is None:
        raise RuntimeError(f"{package}: no base.apk after install")
    if mounted_digest(device, base) != want_digest:
        pending = True
        print(f"{package}: mount patched base.apk")
        if apply:
            mount(device, package, base)
            if mounted_digest(device, base) != want_digest:
                raise RuntimeError(f"{package}: mount did not take effect")
    elif not pending:
        print(f"{package}: patched {app['version']}: match")
    return pending


def reconcile_script(device, apply):
    current = deploy.root_shell(device, "sh", "-c", f"cat {SCRIPT} 2>/dev/null || true")
    if current.strip() == mount_script().strip():
        print("morphe boot script: match")
        return False
    print("morphe boot script: update")
    if apply:
        with tempfile.TemporaryDirectory(prefix="morphe-") as directory:
            local = Path(directory) / "morphe-mount.sh"
            local.write_text(mount_script(), encoding="utf-8")
            push_root(device, local, SCRIPT, mode="755")
    return True


def stale(device, declared):
    out = deploy.root_shell(device, "sh", "-c", f"ls {STORE} 2>/dev/null || true")
    present = {name.removesuffix(".apk") for name in out.split() if name.endswith(".apk")}
    return sorted(present - set(declared))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--serial", required=True)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--identity", action="append", default=[], metavar="PROP=VALUE")
    parser.add_argument("command", choices=("plan", "apply"), nargs="?", default="plan")
    args = parser.parse_args()
    apps = read_manifest(args.manifest)
    if not args.identity or any("=" not in item for item in args.identity):
        parser.error("pass the device identity as --identity PROP=VALUE")

    device = deploy.AdbDevice(args.serial)
    for key, expected in (item.split("=", 1) for item in args.identity):
        actual = device.shell("getprop", key)
        if actual != expected:
            raise SystemExit(f"{args.serial}: {key}={actual!r}, expected {expected!r}; refusing to touch this device")
    deploy.require_root(device)

    apply = args.command == "apply"
    ksu = has_ksud(device)
    pending = False
    for package in sorted(apps):
        pending |= reconcile_app(device, package, apps[package], apply, ksu)
    for package in stale(device, apps):
        pending = True
        print(f"{package}: unmount (no longer declared; stock install kept)")
        if apply:
            unmount(device, package)
    pending |= reconcile_script(device, apply)
    return 3 if pending and not apply else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ValueError, subprocess.CalledProcessError) as error:
        detail = getattr(error, "stderr", None)
        print(f"error: {error}{': ' + detail.strip() if detail else ''}", file=sys.stderr)
        sys.exit(1)
