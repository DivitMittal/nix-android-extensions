"""SharedPreferences XML helpers shared by the root-backed app reconcilers."""

from contextlib import contextmanager
import hashlib
from pathlib import Path
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET

import deploy  # ../keyboard/deploy.py: AdbDevice, root_shell, require_root


def element(key, value):
    if isinstance(value, dict) and set(value) == {"type", "value"}:
        tag, raw = value["type"], value["value"]
        if tag == "boolean":
            return ET.Element("boolean", {"name": key, "value": str(bool(raw)).lower()})
        if tag in ("int", "long"):
            return ET.Element(tag, {"name": key, "value": str(int(raw))})
        if tag == "float":
            return ET.Element("float", {"name": key, "value": repr(float(raw))})
        if tag == "string":
            node = ET.Element("string", {"name": key})
            node.text = str(raw)
            return node
        if tag == "set":
            return element(key, list(raw))
        raise ValueError(f"unsupported explicit preference type for {key}: {tag!r}")
    if isinstance(value, bool):
        return ET.Element("boolean", {"name": key, "value": str(value).lower()})
    if isinstance(value, int):
        return ET.Element("int", {"name": key, "value": str(value)})
    if isinstance(value, float):
        return ET.Element("float", {"name": key, "value": repr(value)})
    if isinstance(value, str):
        node = ET.Element("string", {"name": key})
        node.text = value
        return node
    if isinstance(value, (list, tuple, set, frozenset)):
        strings = list(value)
        if any(not isinstance(item, str) for item in strings):
            raise ValueError(f"string set values must be strings for {key}")
        node = ET.Element("set", {"name": key})
        for item in strings:
            child = ET.SubElement(node, "string")
            child.text = item
        return node
    raise ValueError(f"unsupported preference type for {key}: {type(value).__name__}")


def strings_of(node):
    return [child.text or "" for child in node if child.tag == "string"]


def same(node, wanted):
    if node is None or node.tag != wanted.tag:
        return False
    if wanted.tag == "string":
        return (node.text or "") == (wanted.text or "")
    if wanted.tag == "set":
        return strings_of(node) == strings_of(wanted)
    if wanted.tag == "float":
        return float(node.get("value")) == float(wanted.get("value"))
    return node.get("value") == wanted.get("value")


def merge(root, values):
    """Return (changed keys, new root) with `values` set and every other key kept.

    `None` removes a key. When an existing key is `int`, `long`, or `float` and the
    declared value is a plain number (not a bool or explicit `{type, value}`), the
    existing XML tag wins so e.g. a `long` stays a `long`.
    """
    existing = {node.get("name"): node for node in root if node.get("name") is not None}
    wanted = {}
    removed = set()
    changed = []
    for key, value in values.items():
        current = existing.get(key)
        if value is None:
            removed.add(key)
            if current is not None:
                changed.append(key)
            continue
        if (
            current is not None
            and isinstance(value, (int, float))
            and not isinstance(value, bool)
            and current.tag in ("int", "long", "float")
        ):
            node = element(key, {"type": current.tag, "value": value})
        else:
            node = element(key, value)
        wanted[key] = node
        if not same(current, node):
            changed.append(key)
    result = ET.Element("map")
    result.extend(node for node in root if node.get("name") not in wanted and node.get("name") not in removed)
    result.extend(wanted.values())
    return changed, result


def exists(device, path):
    return deploy.root_shell(device, "sh", "-c", f'if [ -e "{path}" ]; then echo yes; fi') == "yes"


def read_raw(device, path):
    if not exists(device, path):
        return b""
    return deploy.root_shell(device, "cat", path).encode("utf-8")


def read(device, path):
    raw = read_raw(device, path)
    return ET.fromstring(raw) if raw.strip() else ET.Element("map")


def serialize(root):
    return b"<?xml version='1.0' encoding='utf-8' standalone='yes' ?>\n" + ET.tostring(root, encoding="utf-8") + b"\n"


def push(device, path, data, owner, mode="660", dir_mode="771", expected_sha256=None):
    """Install `data` at `path` as owner:owner via a staging dir, fixing SELinux labels."""
    if expected_sha256 is not None:
        actual = hashlib.sha256(read_raw(device, path)).hexdigest()
        if actual != expected_sha256:
            raise RuntimeError(f"{path} changed on device before write (expected {expected_sha256}, got {actual})")
    with tempfile.NamedTemporaryFile("wb", delete=False) as local:
        local.write(data)
        staged = Path(local.name)
    directory = None
    try:
        directory = device.shell("mktemp", "-d", "/data/local/tmp/android-ext.XXXXXXXX")
        device.adb("push", str(staged), directory + "/file")
        parent = str(Path(path).parent)
        if not exists(device, parent):
            deploy.root_shell(device, "mkdir", "-p", parent)
            deploy.root_shell(device, "chown", f"{owner}:{owner}", parent)
            deploy.root_shell(device, "chmod", dir_mode, parent)
        deploy.root_shell(device, "cp", directory + "/file", path)
        deploy.root_shell(device, "chown", f"{owner}:{owner}", path)
        deploy.root_shell(device, "chmod", mode, path)
        deploy.root_shell(device, "restorecon", "-R", parent)
    finally:
        staged.unlink()
        if directory is not None:
            device.shell("rm", "-rf", directory)


@contextmanager
def home_app_stopped(device, package, activity, settle_seconds=2.0):
    """Disable and force-stop a HOME launcher while its prefs change, then restore it.

    Android immediately respawns the active HOME app after `am force-stop`, letting
    it flush stale in-memory prefs over our write. Disabling it prevents respawn;
    disabling also drops the HOME role, so the `finally` block hands the role back
    and starts the launcher activity again.
    """
    deploy.root_shell(device, "pm", "disable-user", "--user", "0", package)
    try:
        deploy.root_shell(device, "am", "force-stop", "--user", "0", package)
        if settle_seconds > 0:
            time.sleep(settle_seconds)
        try:
            pid = deploy.root_shell(device, "pidof", package)
        except subprocess.CalledProcessError:
            pid = ""
        if pid.strip():
            raise RuntimeError(f"{package} is still running (pid {pid.strip()}) after force-stop")
        yield
    finally:
        deploy.root_shell(device, "pm", "enable", "--user", "0", package)
        for cmd in (
            ("cmd", "role", "add-role-holder", "--user", "0", "android.app.role.HOME", package, "0"),
            ("am", "start", "-n", f"{package}/{activity}"),
        ):
            try:
                deploy.root_shell(device, *cmd)
            except subprocess.CalledProcessError:
                pass


def verify_identity(device, identity):
    if device.adb("get-state") != "device":
        raise RuntimeError("Unlock the phone and authorize this computer for USB debugging")
    for key, expected in identity.items():
        actual = device.shell("getprop", key)
        if actual != expected:
            raise RuntimeError(f"identity mismatch for {key}: expected {expected!r}, got {actual!r}")


def require_package(device, package):
    try:
        installed = device.shell("pm", "path", package).startswith("package:")
    except Exception:  # noqa: BLE001 - pm exits non-zero when absent
        installed = False
    if not installed:
        raise RuntimeError(f"{package} is not installed; run android-rebuild switch first")


def app_uid(device, package):
    return deploy.root_shell(device, "stat", "-c", "%u", f"/data/data/{package}")
