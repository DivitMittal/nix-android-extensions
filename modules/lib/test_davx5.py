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

ROOT = "https://dav.example.com"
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
        "name": "personal", "username": USER, "urls": [ROOT + "/cal/"],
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
        db.execute("CREATE TABLE homeset (id INTEGER PRIMARY KEY, serviceId INTEGER, url TEXT)")
        for index, (service, principal, home) in enumerate(rows):
            db.execute("INSERT INTO service VALUES (?, 'x', ?, ?)", (index, service, principal))
            db.execute("INSERT INTO homeset VALUES (NULL, ?, ?)", (index, home))
        db.commit()


class DiscoveryTests(unittest.TestCase):
    def test_calendars_from_base_and_contacts_from_well_known(self):
        dav = FakeDav(USER, PASSWORD)
        for service, counts in (("caldav", (2, 1)), ("carddav", (1, 1))):
            found = davx5.discover(dav, ROOT + "/cal/", service, no_dns)
            self.assertEqual(found["principal"], ROOT + PRINCIPAL)
            self.assertEqual(davx5.collections(dav, found), counts)

    def test_dns_is_the_last_resort(self):
        found = davx5.discover(FakeDav(USER, PASSWORD), ROOT + "/nothing/", "caldav", lambda *_: [ROOT + "/cal/"])
        self.assertEqual(found["principal"], ROOT + PRINCIPAL)

    def test_principal_must_offer_the_service(self):
        self.assertFalse(davx5.usable(davx5.discover(CalendarOnly(USER, PASSWORD), ROOT + "/cal/", "carddav", no_dns)))

    def test_wrong_password_is_reported(self):
        found = davx5.discover(FakeDav(USER, "wrong"), ROOT + "/cal/", "caldav", no_dns)
        self.assertFalse(davx5.usable(found))
        self.assertIn("HTTP 401", found["errors"])

    def test_password_needs_tls(self):
        with self.assertRaisesRegex(RuntimeError, "TLS"):
            davx5.Dav(USER, PASSWORD).send("OPTIONS", "http://dav.example.com/", {}, None)


class SurveyTests(unittest.TestCase):
    def test_output_names_the_account_but_no_address_or_password(self):
        rows, output = quiet(lambda: list(davx5.survey([account()], FakeDav, no_dns)))
        self.assertEqual([found["service"] for found in rows[0][3]], ["carddav", "caldav"])
        self.assertIn("personal: dav.example.com: 1 contacts, 1 writable; 2 calendars, 1 writable", output)
        self.assertNotIn(USER, output)
        self.assertNotIn(PASSWORD, output)

    def test_later_urls_only_fill_gaps(self):
        both = [ROOT + "/cal/", ROOT + "/contacts/"]
        rows, _ = quiet(lambda: list(davx5.survey([account(urls=both)], FakeDav, no_dns)))
        self.assertEqual([row[2] for row in rows], both[:1])

        class Split(FakeDav):
            def send(self, method, url, headers, body):
                return (404, {}, b"") if "well-known" in url else super().send(method, url, headers, body)

        rows, _ = quiet(lambda: list(davx5.survey([account(urls=[ROOT + "/nothing/", *both])], Split, no_dns)))
        self.assertEqual([row[2] for row in rows], both[:1])

        class CalendarFirst(FakeDav):
            """Contacts only behind their own principal, as with Google's two addresses."""

            def send(self, method, url, headers, body):
                if method == "OPTIONS":
                    return 200, {"dav": "addressbook" if url.endswith("/a/") else "calendar-access"}, b""
                if "well-known" in url:
                    return 404, {}, b""
                return super().send(method, url, headers, body)

        urls = [ROOT + "/cal/", ROOT + "/a/"]
        rows, _ = quiet(lambda: list(davx5.survey([account(urls=urls)], CalendarFirst, no_dns)))
        self.assertEqual([(row[2], [f["service"] for f in row[3]]) for row in rows],
                         [(urls[0], ["caldav"]), (urls[1], ["carddav"])])

    def test_a_failing_account_does_not_stop_the_others(self):
        bad = account(name="old", passwordCommand=[sys.executable, "-c", "print('expired')"])
        rows, output = quiet(lambda: list(davx5.survey([bad, account()], FakeDav, no_dns)))
        self.assertEqual([(row[0]["name"], bool(row[3])) for row in rows], [("old", False), ("personal", True)])
        self.assertIn("old: dav.example.com: no contacts (HTTP 401); no calendars (HTTP 401)", output)

    def test_password_is_the_first_line(self):
        self.assertEqual(davx5.read_password(account()), PASSWORD)
        self.assertIsNone(davx5.read_password(account(passwordCommand=[sys.executable, "-c", "raise SystemExit(1)"])))
        with self.assertRaisesRegex(RuntimeError, "not on this controller"):
            davx5.read_password(account(passwordCommand=["no-such-password-helper"]))


class StoredTests(unittest.TestCase):
    def test_every_service_must_be_stored(self):
        services = [davx5.discover(FakeDav(USER, PASSWORD), ROOT + "/cal/", s, no_dns) for s in davx5.SERVICES]
        with tempfile.TemporaryDirectory() as directory:
            # Room stores what OkHttp made of the URL, so '@' may be escaped.
            write_database(directory, [("caldav", f"{ROOT}/p/user%40example.com/", f"{ROOT}/h/")])
            stored = davx5.stored_services(directory)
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
        self.assertIn("not set up: personal", output)

    def test_password_in_logcat_stops(self):
        with self.assertRaisesRegex(RuntimeError, "logcat"):
            self.run_reconcile(True, log=f"am: {PASSWORD}")


class ManifestTests(unittest.TestCase):
    def test_check_manifest(self):
        davx5.check_manifest(manifest())
        for bad in (
            manifest(preselect="some"), manifest(package="nope"), manifest(accounts=[account(passwordCommand=[])]),
            manifest(accounts=[account(urls=["http://dav.example.com/"])]), {**manifest(), "extra": 1},
        ):
            with self.assertRaises(ValueError):
                davx5.check_manifest(bad)


if __name__ == "__main__":
    unittest.main()
