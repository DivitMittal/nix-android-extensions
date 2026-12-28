"""Check, plan or add DAVx5 accounts, with app passwords from a command per account.

`check` needs no phone. It logs in to every declared server from the controller
and repeats DAVx5's own service detection (DavResourceFinder, 4.5.24), so it
says in advance which accounts the app will accept and what it will find. It fails
when an account lacks a service it is declared to have.

`plan` and `apply` compare that with the services DAVx5 already has. For each
missing account, `apply` opens DAVx5's login screen with the address, user name
and app password filled in, through the extras its LoginActivity documents. The
person taps Login and Finish, and the next account opens once DAVx5 has stored
this one. Existing accounts are never changed or removed.

The command that carries the password goes to `adb shell` on stdin, so it is not
in any argument list on the controller. On the phone, `am` hands it to `cmd` as
an argument for a moment, which only root and the adb shell can read. Android
logs such an intent as "(has extras)"; `apply` still searches logcat afterwards.
"""

import argparse
import base64
from contextlib import closing
import http.client
import json
from pathlib import Path
import re
import shlex
import sqlite3
import ssl
import subprocess
import sys
import tempfile
import time
from urllib.parse import quote, unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

import deploy
import prefs

ACTIVITY = "at.bitfire.davdroid.ui.setup.LoginActivity"
PACKAGE_NAME = re.compile(r"[A-Za-z]\w*(?:\.[A-Za-z_]\w*)+")
# Settings.kt: PRESELECT_COLLECTIONS_{NONE,ALL,PERSONAL}
PRESELECT = {"none": 0, "all": 1, "personal": 2}
DAV, CAL, CARD = "{DAV:}", "{urn:ietf:params:xml:ns:caldav}", "{urn:ietf:params:xml:ns:carddav}"
# service: (word used in messages, resource type, home-set property, DAV capability)
SERVICES = {
    "carddav": ("contacts", f"{CARD}addressbook", f"{CARD}addressbook-home-set", "addressbook"),
    "caldav": ("calendars", f"{CAL}calendar", f"{CAL}calendar-home-set", "calendar-access"),
}
# In a URL, stands for the account ID a server keeps its calendars under (Zoho).
ACCOUNT_ID = "%i"
MAX_REDIRECTS = 5
REDIRECTS = (301, 302, 307, 308)


class HttpError(RuntimeError):
    def __init__(self, status):
        super().__init__(f"HTTP {status}")
        self.status = status


FAILURES = (RuntimeError, OSError, http.client.HTTPException, ET.ParseError)


class Dav:
    """The few WebDAV requests DAVx5 makes while it looks for services.

    The password only goes to `hosts` (those of the account's declared URLs) and their
    subdomains, whatever a redirect, an href in an answer or a DNS record says. DAVx5
    itself has no such limit, so an account that needs another host has to declare it.
    """

    def __init__(self, username, password, hosts, timeout=15):
        self.hosts = tuple(host.lower() for host in hosts)
        token = base64.b64encode(f"{username}:{password}".encode()).decode()
        self.headers = {"Authorization": f"Basic {token}", "User-Agent": "nix-android-extensions"}
        self.timeout = timeout

    def send(self, method, url, headers, body):
        """One request. Returns (status, headers with lower-case names, body)."""
        parts = urlsplit(url)
        connection = http.client.HTTPSConnection(
            parts.hostname, parts.port or 443, timeout=self.timeout, context=ssl.create_default_context()
        )
        with closing(connection):
            target = (parts.path or "/") + (f"?{parts.query}" if parts.query else "")
            connection.request(method, target, body=body, headers={**self.headers, **headers})
            response = connection.getresponse()
            return response.status, {k.lower(): v for k, v in response.getheaders()}, response.read()

    def guard(self, url):
        parts = urlsplit(url)
        host = (parts.hostname or "").lower()
        if parts.scheme != "https":
            raise RuntimeError("refused to send the password without TLS")
        if not any(host == own or host.endswith("." + own) for own in self.hosts):
            raise RuntimeError(f"refused to send the password to {host}")

    def request(self, method, url, headers=None, body=None):
        for _ in range(MAX_REDIRECTS + 1):
            self.guard(url)
            status, received, data = self.send(method, url, headers or {}, body)
            if status not in REDIRECTS:
                break
            url = urljoin(url, received.get("location", ""))
        if not 200 <= status < 300:
            raise HttpError(status)
        return url, received, data

    def propfind(self, url, depth, *properties):
        """Return [(href, {property: element})] with only the properties that were found."""
        query = ET.Element(f"{DAV}propfind")
        wanted = ET.SubElement(query, f"{DAV}prop")
        for name in properties:
            ET.SubElement(wanted, name)
        url, _, data = self.request(
            "PROPFIND", url,
            {"Depth": str(depth), "Content-Type": "application/xml; charset=utf-8", "Accept": "text/xml, application/xml"},
            ET.tostring(query),
        )
        found = []
        for response in ET.fromstring(data).iter(f"{DAV}response"):
            values = {}
            for propstat in response.iter(f"{DAV}propstat"):
                if " 200" in propstat.findtext(f"{DAV}status", " 200"):
                    values.update({node.tag: node for prop in propstat.iter(f"{DAV}prop") for node in prop})
            found.append((urljoin(url, response.findtext(f"{DAV}href", "").strip()), values))
        return url, found

    def capabilities(self, url):
        _, received, _ = self.request("OPTIONS", url)
        return {item.strip() for item in received.get("dav", "").split(",")}


def hrefs(node):
    return [] if node is None else [h.text.strip() for h in node.iter(f"{DAV}href") if h.text]


def slash(url):
    return url if url.endswith("/") else url + "/"


def dns_records(name, kind):
    import dns.exception
    import dns.resolver

    try:
        return list(dns.resolver.resolve(name, kind))
    except dns.exception.DNSException:
        return []


def initial_paths(host, service):
    """Host and context paths from the SRV and TXT records DAVx5 looks up (RFC 6764)."""
    name = f"_{service}s._tcp.{host}"
    records = sorted(dns_records(name, "SRV"), key=lambda r: (r.priority, -r.weight))
    paths = [
        text[len("path="):]
        for record in dns_records(name, "TXT")
        for text in (b"".join(record.strings).decode(),)
        if text.startswith("path=/")
    ]
    if records:
        host = f"{records[0].target.to_text(omit_final_dot=True)}:{records[0].port}"
    return [f"https://{host}{path}" for path in [*paths, f"/.well-known/{service}", "/"]]


def discover(dav, base, service, lookup=initial_paths):
    """What DAVx5 would find for `service`: a dict, or None. HTTP errors land in `errors`."""
    _, kind, home_set, capability = SERVICES[service]
    found = {"principal": None, "homes": set(), "collections": set(), "errors": []}

    def attempt(step, *args):
        try:
            return step(*args)
        except FAILURES as error:
            found["errors"].append(str(error))
            return None

    def provides(url):
        return capability in (attempt(dav.capabilities, url) or ())

    def current_principal(url):
        answer = attempt(dav.propfind, url, 0, f"{DAV}current-user-principal")
        for _, values in answer[1] if answer else ():
            for href in hrefs(values.get(f"{DAV}current-user-principal")):
                principal = urljoin(answer[0], href)
                if provides(principal):
                    return principal
        return None

    answer = attempt(
        dav.propfind, base, 0, f"{DAV}resourcetype", f"{DAV}current-user-principal", home_set
    )
    for href, values in answer[1] if answer else ():
        principal = next((urljoin(answer[0], h) for h in hrefs(values.get(f"{DAV}current-user-principal"))), None)
        types = {node.tag for node in values.get(f"{DAV}resourcetype", ())}
        if f"{DAV}principal" in types:
            principal = href
        found["homes"] |= {slash(urljoin(answer[0], h)) for h in hrefs(values.get(home_set))}
        if kind in types:
            found["collections"].add(slash(href))
        if principal and provides(principal):
            found["principal"] = principal

    host = urlsplit(base).hostname
    tried = {base}
    if not found["principal"]:
        well_known = urljoin(base, f"/.well-known/{service}")
        if well_known not in tried:
            tried.add(well_known)
            found["principal"] = current_principal(well_known)
    for url in () if found["principal"] else lookup(host, service):
        if url in tried:
            continue
        tried.add(url)
        found["principal"] = current_principal(url)
        if found["principal"]:
            break

    if found["principal"]:
        answer = attempt(dav.propfind, found["principal"], 0, home_set)
        for _, values in answer[1] if answer else ():
            found["homes"] |= {slash(urljoin(answer[0], h)) for h in hrefs(values.get(home_set))}
    found["service"] = service
    return found


def usable(found):
    return bool(found["principal"] or found["homes"] or found["collections"])


def needs_tick(found):
    """True when DAVx5 only knows the collection itself: `preselect` works on listed ones."""
    return not (found["principal"] or found["homes"])


def resolve(dav, url, username):
    """Fill in the account ID. Zoho lists it under the user name, and nowhere under /caldav/.

    The ID identifies the account, so it is looked up on every run and never printed.
    """
    before, marker, _ = url.partition(ACCOUNT_ID)
    if not marker:
        return url
    _, answer = dav.propfind(f"{before}{quote(username, safe='@')}/", 1, f"{DAV}resourcetype", f"{DAV}displayname")
    words = [part for href, _ in answer for part in urlsplit(href).path.split("/")]
    words += [text.strip() for _, values in answer for node in values.values() for text in node.itertext()]
    found = next((word for word in words if re.fullmatch(r"[0-9A-Za-z]{32}", word)), None)
    if not found:
        raise RuntimeError("the server did not list an account ID")
    return url.replace(ACCOUNT_ID, found)


def collections(dav, found):
    """(readable, writable) collections; writable as the server reports it."""
    kind = SERVICES[found["service"]][1]
    readable, writable = set(), set()
    for url, depth in [*((home, 1) for home in found["homes"]), *((one, 0) for one in found["collections"])]:
        _, answer = dav.propfind(url, depth, f"{DAV}resourcetype", f"{DAV}current-user-privilege-set")
        for href, values in answer:
            if kind not in {node.tag for node in values.get(f"{DAV}resourcetype", ())}:
                continue
            readable.add(href)
            granted = values.get(f"{DAV}current-user-privilege-set")
            names = {node.tag for node in granted.iter()} if granted is not None else {f"{DAV}all"}
            if names & {f"{DAV}all", f"{DAV}write", f"{DAV}write-content", f"{DAV}bind"}:
                writable.add(href)
    return len(readable), len(writable)


def read_password(account):
    """First line of the account's password command, or None. The command's errors stay visible."""
    try:
        result = subprocess.run(account["passwordCommand"], stdout=subprocess.PIPE, text=True, check=False)
    except FileNotFoundError:
        raise RuntimeError(f"{account['passwordCommand'][0]} is not on this controller") from None
    return None if result.returncode else (result.stdout.splitlines() or [""])[0].strip() or None


def reason(found):
    """The error that best explains a missing service: a refusal, else the last one."""
    errors = found["errors"]
    return next((e for e in errors if "401" in e or "403" in e or "refused" in e), errors[-1] if errors else "not offered")


def survey(accounts, client=Dav, lookup=initial_paths):
    """Log in to every account. Returns (logins, missing).

    A login is (account, password, base URL, services). A URL only counts for services the
    account's earlier URLs did not offer. `missing` names every account and service that is
    declared but was not found; one account that fails does not stop the others.
    """
    logins, missing = [], []
    for account in accounts:
        name, password = account["name"], read_password(account)
        wanted = [service for service in SERVICES if service in account["services"]]
        if not password:
            print(f"{name}: its password command gave nothing, skipped")
            missing.append(f"{name} (no password)")
            continue
        dav = client(account["username"], password, [urlsplit(url).hostname for url in account["urls"]])
        for template in account["urls"]:
            host = urlsplit(template).hostname
            try:
                base = resolve(dav, template, account["username"])
            except FAILURES as error:
                print(f"{name}: {host}: no account ID ({error})")
                continue
            services, report = [], []
            for service in list(wanted):
                word = SERVICES[service][0]
                found = discover(dav, base, service, lookup)
                if not usable(found):
                    report.append(f"no {word} ({reason(found)})")
                    continue
                services.append(found)
                wanted.remove(service)
                try:
                    readable, writable = collections(dav, found)
                    report.append(f"{readable} {word}, {writable} writable")
                except FAILURES as error:
                    report.append(f"{word} found but not listed ({error})")
            print(f"{name}: {host}: {'; '.join(report)}")
            if services:
                logins.append((account, password, base, services))
            if not wanted:
                break
        missing += [f"{name} {SERVICES[service][0]}" for service in wanted]
    return logins, missing


def normalize(url):
    parts = urlsplit(url)
    return f"{(parts.hostname or '').lower()}{slash(unquote(parts.path))}"


def stored_services(directory):
    """{(service, URL)} for what DAVx5 knows in a copy of its services.db."""
    with closing(sqlite3.connect(Path(directory) / "services.db")) as db:
        rows = db.execute("SELECT type, principal FROM service WHERE principal IS NOT NULL").fetchall()
        for table in ("homeset", "collection"):
            rows += db.execute(f"SELECT s.type, t.url FROM {table} t JOIN service s ON s.id = t.serviceId").fetchall()
    return {(service, normalize(url)) for service, url in rows}


def device_services(device, package):
    path = f"/data/data/{package}/databases/services.db"
    if not prefs.exists(device, path):
        return set()
    with tempfile.TemporaryDirectory() as directory:
        for suffix in ("", "-wal"):
            if prefs.exists(device, path + suffix):
                data = base64.b64decode("".join(deploy.root_shell(device, "base64", path + suffix).split()))
                (Path(directory) / f"services.db{suffix}").write_bytes(data)
        return stored_services(directory)


def is_stored(services, stored):
    """True when DAVx5 already syncs every service this login offers."""
    return all(
        any((found["service"], normalize(url)) in stored
            for url in [found["principal"], *found["homes"], *found["collections"]] if url)
        for found in services
    )


def login_command(package, base, username, password):
    # `davx5://host/path` opens "Login with URL" directly; the app turns it into https.
    return shlex.join([
        "am", "start", "-n", f"{package}/{ACTIVITY}", "-a", "android.intent.action.VIEW",
        "-d", "davx5" + base.removeprefix("https"), "--es", "username", username, "--es", "password", password,
    ])


def open_login(device, package, base, username, password):
    result = subprocess.run(
        [getattr(device, "adb_path", "adb"), "-s", device.serial, "shell", "sh"],
        input=login_command(package, base, username, password) + "\n",
        text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False,
    )
    if result.returncode or "Error" in result.stdout:
        raise RuntimeError("DAVx5's login screen did not open; unlock the phone and try again")


def wait_until_stored(device, package, services, timeout, interval=3):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        time.sleep(interval)
        try:
            if is_stored(services, device_services(device, package)):
                return True
        except sqlite3.DatabaseError:
            pass  # copied while DAVx5 was writing
    return False


def check_manifest(manifest):
    if set(manifest) != {"package", "preselect", "accounts"}:
        raise ValueError("manifest keys differ")
    if not PACKAGE_NAME.fullmatch(manifest["package"]):
        raise ValueError(f"bad package name {manifest['package']!r}")
    if manifest["preselect"] not in PRESELECT:
        raise ValueError(f"unknown preselect {manifest['preselect']!r}")
    for account in manifest["accounts"]:
        if set(account) != {"name", "username", "passwordCommand", "urls", "services"} or not all(account.values()):
            raise ValueError("an account needs a name, a username, a password command, a URL and a service")
        if not set(account["services"]) <= set(SERVICES):
            raise ValueError(f"{account['name']}: services are {', '.join(SERVICES)}")
        if not all(url.startswith("https://") and urlsplit(url).hostname for url in account["urls"]):
            raise ValueError(f"{account['name']}: URLs must be https")


def reconcile(device, manifest, apply, timeout=300, client=Dav, lookup=initial_paths):
    package = manifest["package"]
    settings = {"preselect_collections": PRESELECT[manifest["preselect"]]}
    path = f"/data/data/{package}/shared_prefs/{package}_preferences.xml"
    changed, merged = prefs.merge(prefs.read(device, path), settings)
    if changed:
        print(f"preselect: {manifest['preselect']}")
        if apply:
            owner = prefs.app_uid(device, package)
            prefs.write_while_stopped(device, package, [(path, prefs.serialize(merged), "660", "771")], owner)
            if prefs.merge(prefs.read(device, path), settings)[0]:
                raise RuntimeError("DAVx5 preferences did not match after writing")

    pending, first = [], {}
    stored = device_services(device, package)
    logins, failed = survey(manifest["accounts"], client, lookup)
    for account, password, base, services in logins:
        first.setdefault(account["name"], base)
        if is_stored(services, stored):
            print(f"{account['name']}: already in DAVx5")
        else:
            pending.append((account, password, base, services))
            print(f"{account['name']}: to add")

    if apply:
        for account, password, base, services in pending:
            name = account["name"]
            # DAVx5 suggests the same account name for every URL of an account and wants it unique.
            rename = "" if first[name] == base else "add a word to the account name if it is taken, "
            print(f"{name}: on the phone, tap Login, dismiss any offer to save the password, {rename}then tap Finish")
            open_login(device, package, base, account["username"], password)
            if wait_until_stored(device, package, services, timeout):
                print(f"{name}: added")
                for found in filter(needs_tick, services):
                    print(f"{name}: tick its {SERVICES[found['service']][0]} in DAVx5 to start syncing them")
            else:
                failed.append(name)
                print(f"{name}: not added")
            if password in device.adb("logcat", "-d", "-b", "all"):
                raise RuntimeError(f"{name}: the app password is in logcat; run `adb logcat -b all -c`, then replace it")
        pending = []
    if failed:
        print(f"missing: {', '.join(failed)}")
        return 1
    if pending or (changed and not apply):
        return 3
    print("davx5: verified" if apply else "davx5: matches")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--identity", action="append", default=[], metavar="PROP=VALUE")
    parser.add_argument("--serial")
    parser.add_argument("--only", action="append", metavar="ACCOUNT", help="limit to this account (repeatable)")
    parser.add_argument("--timeout", type=int, default=300, help="seconds to wait for the taps on each account")
    parser.add_argument("--check-manifest", action="store_true")
    parser.add_argument("command", choices=("check", "plan", "apply"), nargs="?", default="plan")
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    check_manifest(manifest)
    if args.check_manifest:
        return 0
    if args.only:
        unknown = set(args.only) - {account["name"] for account in manifest["accounts"]}
        if unknown:
            parser.error(f"unknown account {', '.join(sorted(unknown))}")
        manifest["accounts"] = [a for a in manifest["accounts"] if a["name"] in args.only]
    if args.command != "check" and not args.serial:
        parser.error("--serial is required")
    if args.command == "check":
        _, missing = survey(manifest["accounts"])
        print(f"missing: {', '.join(missing)}" if missing else "davx5: every account offers what it should")
        return 1 if missing else 0
    device = deploy.AdbDevice(args.serial)
    prefs.verify_identity(device, dict(item.split("=", 1) for item in args.identity))
    deploy.require_root(device)
    prefs.require_package(device, manifest["package"])
    return reconcile(device, manifest, args.command == "apply", args.timeout)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ValueError) as error:
        sys.exit(f"error: {error}")
