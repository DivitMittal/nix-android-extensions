"""Device-free checks for the DAVx5 account tool."""

import base64
from contextlib import closing
import contextlib
import io
from pathlib import Path
import shlex
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

import davx5

HOST = "dav.example.com"
ROOT = f"https://{HOST}"
USER, PASSWORD = "user@example.com", "p4ss w0rd'$&"
PRINCIPAL = f"/p/{USER}/"


def multistatus(*responses):
    body = "".join(
        f"<response><href>{href}</href><propstat><prop>{props}</prop><status>HTTP/1.1 200 OK</status></propstat></response>"
        for href, props in responses
    )
    return (
        '<multistatus xmlns="DAV:" xmlns:C="urn:ietf:params:xml:ns:caldav"'
        f' xmlns:A="urn:ietf:params:xml:ns:carddav">{body}</multistatus>'
    ).encode()


PRINCIPAL_PROPS = f"<current-user-principal><href>{PRINCIPAL}</href></current-user-principal>"
WRITE = "<current-user-privilege-set><privilege><write/></privilege></current-user-privilege-set>"
READ = "<current-user-privilege-set><privilege><read/></privilege></current-user-privilege-set>"
CALENDAR = "<resourcetype><collection/><C:calendar/></resourcetype>"


class FakeDav(davx5.Dav):
    """A server with calendars, contacts behind a .well-known redirect, and Basic auth."""

    contacts = True

    def send(self, method, url, headers, body):
        want = "Basic " + base64.b64encode(f"{USER}:{PASSWORD}".encode()).decode()
        if self.headers["Authorization"] != want:
            return 401, {}, b""
        path = url.removeprefix(ROOT)
        if method == "OPTIONS":
            return 200, {"dav": "1, calendar-access" + (", addressbook" if self.contacts else "")}, b""
        if path == "/.well-known/carddav":
            return (301, {"location": "/contacts/"}, b"") if self.contacts else (404, {}, b"")
        answers = {
            "/cal/": [("/cal/", PRINCIPAL_PROPS)],
            "/contacts/": [("/contacts/", PRINCIPAL_PROPS)],
            PRINCIPAL: [(PRINCIPAL, "<C:calendar-home-set><href>/h</href></C:calendar-home-set>"
                                    "<A:addressbook-home-set><href>/a/</href></A:addressbook-home-set>")],
            "/h/": [("/h/", "<resourcetype><collection/></resourcetype>"),
                    ("/h/own/", CALENDAR + WRITE), ("/h/holidays/", CALENDAR + READ)],
            "/a/": [("/a/book/", "<resourcetype><A:addressbook/></resourcetype>" + WRITE)],
        }
        return (207, {}, multistatus(*answers[path])) if path in answers else (404, {}, b"")


class CalendarOnly(FakeDav):
    contacts = False


def no_dns(host, service):
    return []


def account(**changes):
    return {
        "name": "personal", "username": USER, "urls": [ROOT + "/cal/"], "services": ["caldav", "carddav"],
        "passwordCommand": [sys.executable, "-c", f"print({PASSWORD!r}); print('note')"], **changes,
    }


def manifest(**changes):
    return {"package": "at.bitfire.davdroid", "preselect": "personal", "accounts": [account()], **changes}


def quiet(function, *args, **kwargs):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        return function(*args, **kwargs), out.getvalue()


def write_database(directory, rows):
    with closing(sqlite3.connect(Path(directory) / "services.db")) as db:
        db.execute("CREATE TABLE service (id INTEGER PRIMARY KEY, accountName TEXT, type TEXT, principal TEXT)")
        for table in ("homeset", "collection"):
            db.execute(f"CREATE TABLE {table} (id INTEGER PRIMARY KEY, serviceId INTEGER, url TEXT)")
        for index, (service, principal, home) in enumerate(rows):
            db.execute("INSERT INTO service VALUES (?, 'x', ?, ?)", (index, service, principal))
            db.execute("INSERT INTO homeset VALUES (NULL, ?, ?)", (index, home))
        db.commit()


class DiscoveryTests(unittest.TestCase):
    def test_calendars_from_base_and_contacts_from_well_known(self):
        dav = FakeDav(USER, PASSWORD, [HOST])
        for service, counts in (("caldav", (2, 1)), ("carddav", (1, 1))):
            found = davx5.discover(dav, ROOT + "/cal/", service, no_dns)
            self.assertEqual(found["principal"], ROOT + PRINCIPAL)
            self.assertEqual(davx5.collections(dav, found), counts)

    def test_dns_is_the_last_resort(self):
        found = davx5.discover(FakeDav(USER, PASSWORD, [HOST]), ROOT + "/nothing/", "caldav", lambda *_: [ROOT + "/cal/"])
        self.assertEqual(found["principal"], ROOT + PRINCIPAL)

    def test_principal_must_offer_the_service(self):
        self.assertFalse(davx5.usable(davx5.discover(CalendarOnly(USER, PASSWORD, [HOST]), ROOT + "/cal/", "carddav", no_dns)))

    def test_wrong_password_is_reported(self):
        found = davx5.discover(FakeDav(USER, "wrong", [HOST]), ROOT + "/cal/", "caldav", no_dns)
        self.assertFalse(davx5.usable(found))
        self.assertIn("HTTP 401", found["errors"])

    def test_discovery_does_not_probe_the_same_url_twice(self):
        for base, expected in (
            (ROOT + "/one/events/", [ROOT + "/one/events/", ROOT + "/.well-known/caldav", ROOT + "/"]),
            (ROOT + "/", [ROOT + "/", ROOT + "/.well-known/caldav"]),
        ):
            probed = []

            class Recorder(davx5.Dav):
                def send(self, method, url, headers, body):
                    probed.append(url)
                    return 404, {}, b""

            lookup = lambda *_: [ROOT + "/.well-known/caldav", ROOT + "/"]
            davx5.discover(Recorder(USER, PASSWORD, [HOST]), base, "caldav", lookup)
            self.assertEqual(probed, expected)


class GuardTests(unittest.TestCase):
    """The password must not follow a server to another provider."""

    def requests(self, hosts, start, answers):
        """Hosts that got the Authorization header while following `answers` from `start`."""
        sent = []

        class Recorder(davx5.Dav):
            def send(self, method, url, headers, body):
                sent.append(davx5.urlsplit(url).hostname)
                return answers.get(url, (207, {}, multistatus(("/", ""))))

        dav = Recorder(USER, PASSWORD, hosts)
        try:
            dav.propfind(start, 0, f"{davx5.DAV}resourcetype")
        except RuntimeError as error:
            return sent, str(error)
        return sent, None

    def test_redirects_within_the_provider_work(self):
        for hosts, start, target in (
            (["icloud.com"], "https://icloud.com/.well-known/caldav", "https://p42-caldav.icloud.com/1/principal/"),
            (["www.google.com", "www.googleapis.com"], "https://www.google.com/.well-known/carddav",
             "https://www.googleapis.com/carddav/v1/principals/"),
            ([HOST], ROOT + "/", ROOT + ":8443/dav/"),
        ):
            sent, error = self.requests(hosts, start, {start: (301, {"location": target}, b"")})
            self.assertIsNone(error)
            self.assertEqual(sent, [davx5.urlsplit(start).hostname, davx5.urlsplit(target).hostname])

    def test_other_hosts_never_get_the_password(self):
        for target in (
            "https://evil.example.net/", "https://notdav.example.com/", "https://example.com/",
            "https://dav.example.com.evil.net/", "https://dav.example.com@evil.net/", "//evil.net/",
        ):
            sent, error = self.requests([HOST], ROOT + "/", {ROOT + "/": (302, {"location": target}, b"")})
            self.assertEqual(sent, [HOST], target)
            self.assertIn("refused to send the password to", error)

    def test_password_needs_tls(self):
        sent, error = self.requests([HOST], ROOT + "/", {ROOT + "/": (302, {"location": f"http://{HOST}/"}, b"")})
        self.assertEqual(sent, [HOST])
        self.assertIn("without TLS", error)

    def test_hrefs_and_dns_are_covered_too(self):
        sent = []

        class Foreign(davx5.Dav):
            def send(self, method, url, headers, body):
                sent.append(davx5.urlsplit(url).hostname)
                return 207, {"dav": "calendar-access"}, multistatus(
                    ("/", "<current-user-principal><href>https://evil.net/p/</href></current-user-principal>"))

        found = davx5.discover(Foreign(USER, PASSWORD, [HOST]), ROOT + "/", "caldav", lambda *_: ["https://evil.net/"])
        self.assertFalse(davx5.usable(found))
        self.assertEqual(set(sent), {HOST})
        self.assertIn("evil.net", davx5.reason(found))


class SurveyTests(unittest.TestCase):
    def survey(self, *accounts, client=FakeDav):
        (logins, missing), output = quiet(davx5.survey, accounts, client, no_dns)
        return [(a["name"], base, [f["service"] for f in found]) for a, _, base, found in logins], missing, output

    def test_output_names_the_account_but_no_address_or_password(self):
        logins, missing, output = self.survey(account())
        self.assertEqual(logins, [("personal", ROOT + "/cal/", ["carddav", "caldav"])])
        self.assertEqual(missing, [])
        self.assertIn("personal: dav.example.com: 1 contacts, 1 writable; 2 calendars, 1 writable", output)
        self.assertNotIn(USER, output)
        self.assertNotIn(PASSWORD, output)

    def test_later_urls_only_fill_gaps(self):
        both = [ROOT + "/cal/", ROOT + "/contacts/"]
        self.assertEqual([login[1] for login in self.survey(account(urls=both))[0]], both[:1])

        class Split(FakeDav):
            """Contacts only behind their own principal, as with Google's two addresses."""

            def send(self, method, url, headers, body):
                if method == "OPTIONS":
                    return 200, {"dav": "addressbook" if url.endswith("/a/") else "calendar-access"}, b""
                if "well-known" in url:
                    return 404, {}, b""
                return super().send(method, url, headers, body)

        urls = [ROOT + "/cal/", ROOT + "/a/"]
        logins, missing, _ = self.survey(account(urls=urls), client=Split)
        self.assertEqual([login[1:] for login in logins], [(urls[0], ["caldav"]), (urls[1], ["carddav"])])
        self.assertEqual(missing, [])

    def test_a_missing_service_is_named(self):
        logins, missing, output = self.survey(account(), client=CalendarOnly)
        self.assertEqual([login[2] for login in logins], [["caldav"]])
        self.assertEqual(missing, ["personal contacts"])
        self.assertIn("no contacts (", output)
        self.assertEqual(self.survey(account(services=["caldav"]), client=CalendarOnly)[1], [])

    def test_a_single_calendar_url_works(self):
        class NoPrincipal(FakeDav):
            def send(self, method, url, headers, body):
                if url != ROOT + "/one/events/":
                    return 404, {}, b""
                return 207, {}, multistatus(("/one/events/", CALENDAR + WRITE))

        logins, missing, output = self.survey(
            account(urls=[ROOT + "/one/events/"], services=["caldav"]), client=NoPrincipal)
        self.assertEqual((len(logins), missing), (1, []))
        self.assertIn("1 calendars, 1 writable", output)

    def test_a_failing_account_does_not_stop_the_others(self):
        bad = account(name="old", passwordCommand=[sys.executable, "-c", "print('expired')"])
        none = account(name="none", passwordCommand=[sys.executable, "-c", "raise SystemExit(1)"])
        logins, missing, output = self.survey(bad, none, account())
        self.assertEqual([login[0] for login in logins], ["personal"])
        self.assertEqual(missing, ["old contacts", "old calendars", "none (no password)"])
        self.assertIn("old: dav.example.com: no contacts (HTTP 401); no calendars (HTTP 401)", output)

    def test_password_is_the_first_line(self):
        self.assertEqual(davx5.read_password(account()), PASSWORD)
        self.assertIsNone(davx5.read_password(account(passwordCommand=[sys.executable, "-c", "raise SystemExit(1)"])))
        with self.assertRaisesRegex(RuntimeError, "not on this controller"):
            davx5.read_password(account(passwordCommand=["no-such-password-helper"]))


class AccountIdTests(unittest.TestCase):
    """Calendars under an account ID, laid out as Zoho does. The IDs are made up."""

    ID = "0123456789abcdef0123456789abcdef"
    URLS = [ROOT + "/caldav/%i/events/", ROOT + "/contacts/"]

    def server(self, listing, status=207):
        events = f"{ROOT}/caldav/{self.ID}/events/"

        class Zoho(FakeDav):
            asked = []

            def send(self, method, url, headers, body):
                self.asked.append((url, headers.get("Depth")))
                if url == f"{ROOT}/caldav/{USER}/":
                    return status, {}, multistatus(*listing) if status == 207 else b""
                if url == events:
                    return 207, {}, multistatus((events.removeprefix(ROOT), CALENDAR + WRITE))
                if "/caldav" in url or "well-known" in url:
                    return 400, {}, b""
                if method == "OPTIONS":
                    return 200, {"dav": "addressbook"}, b""
                return super().send(method, url, headers, body)

        return Zoho

    def survey(self, server):
        return quiet(davx5.survey, [account(urls=self.URLS)], server, no_dns)

    def test_id_is_looked_up_and_never_printed(self):
        for listing in (
            [(f"/caldav/{USER}/", ""), (f"/caldav/{self.ID}/", "")],
            [(f"/caldav/{USER}/", ""), (f"/caldav/{USER}/{self.ID}/events/", "")],
            [(f"/caldav/{USER}/", f"<displayname>{self.ID}</displayname>")],
        ):
            server = self.server(listing)
            (logins, missing), output = self.survey(server)
            self.assertIn((f"{ROOT}/caldav/{USER}/", "1"), server.asked)
            self.assertEqual([base for _, _, base, _ in logins], [f"{ROOT}/caldav/{self.ID}/events/", self.URLS[1]])
            self.assertEqual(missing, [])
            self.assertIn("1 calendars, 1 writable", output)
            self.assertNotIn(self.ID, output)
            self.assertNotIn(USER, output)

    def test_without_an_id_contacts_still_work(self):
        for server in (self.server([(f"/caldav/{USER}/", "")]), self.server([], status=400)):
            (logins, missing), output = self.survey(server)
            self.assertEqual([base for _, _, base, _ in logins], self.URLS[1:])
            self.assertEqual(missing, ["personal calendars"])
            self.assertIn("no account ID (", output)

    def test_only_a_plain_id_reaches_the_url(self):
        for listed in ("../../evil", "0123456789abcdef0123456789abcde", self.ID + "0", "0123456789abcdef?123456789abcdef"):
            dav = self.server([(f"/caldav/{listed}/", "")])(USER, PASSWORD, [HOST])
            with self.assertRaisesRegex(RuntimeError, "account ID"):
                davx5.resolve(dav, self.URLS[0], USER)

    def test_the_lookup_keeps_the_password_with_the_provider(self):
        sent = []

        class Moved(davx5.Dav):
            def send(self, method, url, headers, body):
                sent.append(davx5.urlsplit(url).hostname)
                return 302, {"location": "https://evil.net/"}, b""

        with self.assertRaisesRegex(RuntimeError, "refused to send the password to evil.net"):
            davx5.resolve(Moved(USER, PASSWORD, [HOST]), self.URLS[0], USER)
        self.assertEqual(sent, [HOST])

    def test_other_urls_need_no_lookup(self):
        self.assertEqual(davx5.resolve(None, ROOT + "/cal/", USER), ROOT + "/cal/")

    def test_davx5_cannot_preselect_a_calendar_it_was_pointed_at(self):
        (logins, _), _ = self.survey(self.server([(f"/caldav/{self.ID}/", "")]))
        self.assertEqual([[davx5.needs_tick(f) for f in found] for *_, found in logins], [[True], [False]])


class StoredTests(unittest.TestCase):
    def test_every_service_must_be_stored(self):
        services = [davx5.discover(FakeDav(USER, PASSWORD, [HOST]), ROOT + "/cal/", s, no_dns) for s in davx5.SERVICES]
        with tempfile.TemporaryDirectory() as directory:
            # Room stores what OkHttp made of the URL, so '@' may be escaped.
            write_database(directory, [("caldav", f"{ROOT}/p/user%40example.com/", f"{ROOT}/h/")])
            stored = davx5.stored_services(directory)
        self.assertEqual(len(stored), 2)
        self.assertTrue(davx5.is_stored(services[1:], stored))
        self.assertFalse(davx5.is_stored(services, stored))


class LoginTests(unittest.TestCase):
    def test_command_survives_the_shell(self):
        words = shlex.split(davx5.login_command("at.bitfire.davdroid", ROOT + "/cal/", USER, PASSWORD))
        self.assertEqual(words[words.index("-d") + 1], "davx5://dav.example.com/cal/")
        self.assertEqual(words[-1], PASSWORD)

    def test_password_goes_over_stdin(self):
        device = mock.Mock(serial="S", adb_path="adb")
        with mock.patch.object(davx5.subprocess, "run", return_value=mock.Mock(returncode=0, stdout="")) as run:
            davx5.open_login(device, "at.bitfire.davdroid", ROOT + "/cal/", USER, PASSWORD)
        self.assertEqual(run.call_args.args[0], ["adb", "-s", "S", "shell", "sh"])
        self.assertIn("--es password", run.call_args.kwargs["input"])


class ReconcileTests(unittest.TestCase):
    def run_reconcile(self, apply, stored=(), appears=True, log="", preselected=True):
        device = mock.Mock(serial="S")
        device.adb.return_value = log
        xml = davx5.ET.Element("map")
        if preselected:
            davx5.ET.SubElement(xml, "int", {"name": "preselect_collections", "value": "2"})
        with mock.patch.object(davx5.prefs, "read", return_value=xml), \
                mock.patch.object(davx5, "device_services", return_value=set(stored)), \
                mock.patch.object(davx5, "wait_until_stored", return_value=appears), \
                mock.patch.object(davx5, "open_login") as login:
            code, output = quiet(davx5.reconcile, device, manifest(), apply, client=FakeDav, lookup=no_dns)
        return code, output, login

    def test_plan_changes_nothing(self):
        code, output, login = self.run_reconcile(False, preselected=False)
        self.assertEqual(code, 3)
        self.assertIn("personal: to add", output)
        login.assert_not_called()

    def test_apply_adds_once(self):
        code, _, login = self.run_reconcile(True)
        self.assertEqual((code, login.call_count), (0, 1))
        key = davx5.normalize(ROOT + PRINCIPAL)
        code, output, login = self.run_reconcile(True, stored={("caldav", key), ("carddav", key)})
        self.assertEqual((code, login.call_count), (0, 0))
        self.assertIn("already in DAVx5", output)

    def test_untapped_login_fails(self):
        code, output, _ = self.run_reconcile(True, appears=False)
        self.assertEqual(code, 1)
        self.assertIn("missing: personal", output)

    def test_password_in_logcat_stops(self):
        with self.assertRaisesRegex(RuntimeError, "logcat"):
            self.run_reconcile(True, log=f"am: {PASSWORD}")


class ManifestTests(unittest.TestCase):
    def test_check_manifest(self):
        davx5.check_manifest(manifest())
        for bad in (
            manifest(preselect="some"), manifest(package="nope"), manifest(accounts=[account(passwordCommand=[])]),
            manifest(accounts=[account(urls=["http://dav.example.com/"])]),
            manifest(accounts=[account(services=["webdav"])]), {**manifest(), "extra": 1},
        ):
            with self.assertRaises(ValueError):
                davx5.check_manifest(bad)


if __name__ == "__main__":
    unittest.main()
