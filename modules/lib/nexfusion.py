"""Reconcile NexFusion (a Vector module) over adb + root.

Two stores are converged, and only the declared parts of each:

- Patch sources live in the manager's own `sources` SharedPreferences as one
  JSON array (PatchSource.toJson). Declared sources are added or updated by
  id. Fields the app owns (installedVersion, lastRefreshTime, lastError) are
  kept, and sources declared nowhere are left alone.
- Patch switches are LibXposed remote preferences: group = target package,
  key = "<bundle id>/<patch name>", a Java-serialized Boolean in Vector's
  modules_config.db. Hooked apps read these when they start.

Installing a bundle stays the app's job: NexFusion copies the .nxb into
Vector's remote file storage and its bundle registry itself. When a source
declares `version` and the installed one differs, plan reports it and apply
fails after writing everything else, so the gap is never silent.
"""

import argparse
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

import deploy
import prefs
import vectorprefs

SOURCES_FILE = "sources.xml"
SOURCES_KEY = "sources"
DECLARED_FIELDS = ("name", "url", "prerelease", "enabled")
PACKAGE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+$")
GITHUB_REPO = re.compile(r"^(?:https://github\.com/)?[\w.-]+/[\w.-]+$")
SOURCE_ID = re.compile(r"^[A-Za-z0-9_.-]+$")


def check_manifest(manifest):
    if set(manifest) != {"package", "sources", "patches"}:
        raise ValueError("manifest keys differ")
    if not PACKAGE.match(manifest["package"]):
        raise ValueError(f"bad manager package {manifest['package']!r}")
    for source_id, source in manifest["sources"].items():
        if not SOURCE_ID.match(source_id):
            raise ValueError(f"bad source id {source_id!r}")
        if set(source) != {*DECLARED_FIELDS, "version"}:
            raise ValueError(f"source {source_id}: keys differ")
        url = source["url"]
        if not (GITHUB_REPO.match(url) or url.startswith("https://")):
            raise ValueError(f"source {source_id}: url must be owner/repo or an https bundle JSON URL")
        for flag in ("prerelease", "enabled"):
            if type(source[flag]) is not bool:
                raise ValueError(f"source {source_id}: {flag} must be a bool")
        if source["version"] is not None and not isinstance(source["version"], str):
            raise ValueError(f"source {source_id}: version must be a string or null")
    for bundle, apps in manifest["patches"].items():
        if not PACKAGE.match(bundle):
            raise ValueError(f"bad bundle id {bundle!r}")
        for package, switches in apps.items():
            if not PACKAGE.match(package):
                raise ValueError(f"bad target package {package!r}")
            for name, value in switches.items():
                if not name or "\0" in name:
                    raise ValueError(f"{bundle} {package}: bad patch name {name!r}")
                if type(value) is not bool:
                    raise ValueError(f"{bundle} {package}: {name} must be a bool")


def sources_path(package):
    return f"/data/data/{package}/shared_prefs/{SOURCES_FILE}"


def parse_sources(root):
    """The JSON array the manager stores, or [] when it has never written one."""
    node = next((n for n in root if n.tag == "string" and n.get("name") == SOURCES_KEY), None)
    if node is None or not (node.text or "").strip():
        return []
    value = json.loads(node.text)
    if not isinstance(value, list):
        raise ValueError("NexFusion sources pref is not a JSON array")
    return value


def merge_sources(current, declared):
    """Return (changed ids, merged list). Declared sources are matched by id."""
    by_id = {entry.get("id"): entry for entry in current}
    changed = []
    merged = []
    for entry in current:
        source_id = entry.get("id")
        if source_id not in declared:
            merged.append(entry)
            continue
        wanted = {field: declared[source_id][field] for field in DECLARED_FIELDS}
        if any(entry.get(field) != value for field, value in wanted.items()):
            changed.append(source_id)
        merged.append({**entry, **wanted})
    for source_id, source in declared.items():
        if source_id in by_id:
            continue
        changed.append(source_id)
        merged.append(
            {
                "id": source_id,
                **{field: source[field] for field in DECLARED_FIELDS},
                # The manager classifies anything outside its own lists as CUSTOM.
                "provenance": "CUSTOM",
                "installedVersion": None,
                "lastRefreshTime": 0,
                "lastError": None,
            }
        )
    return changed, merged


def version_gaps(sources, declared):
    """(id, wanted, installed) for each declared version the phone does not have."""
    installed = {entry.get("id"): entry.get("installedVersion") for entry in sources}
    return [
        (source_id, source["version"], installed.get(source_id))
        for source_id, source in declared.items()
        if source["version"] is not None and installed.get(source_id) != source["version"]
    ]


def switch_rows(patches):
    """Remote prefs to write, by target package: {"<bundle>/<patch>": bool}."""
    rows = {}
    for bundle, apps in patches.items():
        for package, switches in apps.items():
            for name, value in switches.items():
                rows.setdefault(package, {})[f"{bundle}/{name}"] = value
    return rows


def sources_xml(root, merged):
    """`root` with the sources key replaced and every other key kept."""
    result = ET.Element("map")
    result.extend(node for node in root if node.get("name") != SOURCES_KEY)
    node = ET.SubElement(result, "string", {"name": SOURCES_KEY})
    node.text = json.dumps(merged, separators=(",", ":"))
    return result


def switch_drift(db_path, manager, rows):
    return {
        package: [key for key, value in values.items() if current.get(key) is not value]
        for package, values in rows.items()
        for current in [vectorprefs.vector_read(db_path, manager, package)]
    }


def reconcile(device, manifest, apply):
    manager = manifest["package"]
    path = sources_path(manager)
    root = prefs.read(device, path)
    current = parse_sources(root)
    changed, merged = merge_sources(current, manifest["sources"])
    for source_id in changed:
        print(f"{manager} source: {source_id}")

    rows = switch_rows(manifest["patches"])
    drift = {}
    if rows:
        local = vectorprefs.pull_database(device)
        try:
            drift = {pkg: keys for pkg, keys in switch_drift(local, manager, rows).items() if keys}
        finally:
            local.unlink()
            local.parent.rmdir()
    for package, keys in drift.items():
        for key in keys:
            print(f"{package} switch: {key}")

    gaps = version_gaps(merged, manifest["sources"])
    for source_id, wanted, installed in gaps:
        print(f"{manager} bundle: {source_id} wants {wanted}, installed {installed or 'nothing'}")

    if not changed and not drift and not gaps:
        print(f"{manager}: matches")
        return 0
    if not apply:
        return 3

    if changed:
        device.shell("am", "force-stop", manager)
        prefs.push(device, path, prefs.serialize(sources_xml(root, merged)), prefs.app_uid(device, manager))
        if merge_sources(parse_sources(prefs.read(device, path)), manifest["sources"])[0]:
            raise RuntimeError(f"{manager} sources did not match after writing")
    for package in drift:
        vectorprefs.vector_write(device, manager, package, rows[package])
    if drift:
        written = vectorprefs.pull_database(device)
        try:
            if any(switch_drift(written, manager, {p: rows[p] for p in drift}).values()):
                raise RuntimeError(f"{manager} patch switches did not match after writing")
        finally:
            written.unlink()
            written.parent.rmdir()
        # Hooked apps read their switches when they start.
        for package in drift:
            device.shell("am", "force-stop", package)
    print(f"{manager}: verified")
    if gaps:
        raise RuntimeError(
            "declared bundle versions are not installed; open NexFusion, Patches, "
            "and install or update: " + ", ".join(f"{s} {w}" for s, w, _ in gaps)
        )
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
