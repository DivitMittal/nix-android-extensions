import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import zipfile

import morphe


class ManifestTests(unittest.TestCase):
    def write(self, data):
        directory = tempfile.mkdtemp()
        path = Path(directory) / "m.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_accepts_declared_apps(self):
        apps = morphe.read_manifest(self.write({"apps": {"com.example.app": {"version": "1.0", "stockFormat": "apk", "dir": "/x"}}}))
        self.assertEqual(apps["com.example.app"]["version"], "1.0")

    def test_rejects_bad_package(self):
        with self.assertRaises(ValueError):
            morphe.read_manifest(self.write({"apps": {"not a package": {"version": "1", "stockFormat": "apk", "dir": "/x"}}}))

    def test_rejects_unknown_fields(self):
        with self.assertRaises(ValueError):
            morphe.read_manifest(self.write({"apps": {"com.example.app": {"version": "1", "stockFormat": "apk", "dir": "/x", "extra": 1}}}))


class StockTests(unittest.TestCase):
    def test_bundle_extracts_top_level_apks_only(self):
        with tempfile.TemporaryDirectory() as directory:
            stock = Path(directory) / "stock.apkm"
            with zipfile.ZipFile(stock, "w") as archive:
                archive.writestr("base.apk", b"b")
                archive.writestr("split_config.arm64_v8a.apk", b"s")
                archive.writestr("info.json", b"{}")
                archive.writestr("Android/obb/x.apk", b"o")
            out = Path(directory) / "out"
            apks = morphe.stock_apks({"dir": directory, "stockFormat": "apkm"}, out)
            self.assertEqual([p.name for p in apks], ["base.apk", "split_config.arm64_v8a.apk"])

    def test_plain_apk_is_used_directly(self):
        apks = morphe.stock_apks({"dir": "/s", "stockFormat": "apk"}, "/unused")
        self.assertEqual(apks, [Path("/s/stock.apk")])


class ProfileTests(unittest.TestCase):
    def test_default_profile_unmounts(self):
        self.assertFalse(morphe.keeps_mounts({"stored": False, "allow_su": False, "non_root": {"use_default": True, "umount_modules": True}}))

    def test_custom_profile_keeps_mounts(self):
        self.assertTrue(morphe.keeps_mounts({"stored": True, "allow_su": False, "non_root": {"use_default": False, "umount_modules": False}}))

    def test_set_keep_mounts_drops_root_block(self):
        device = mock.Mock()
        with mock.patch.object(morphe.deploy, "root_shell") as shell:
            morphe.set_keep_mounts(device, {"key": "com.example.app", "uid": 10001, "stored": False, "allow_su": False, "root": {}})
        pushed = device.adb.call_args.args
        self.assertEqual(pushed[0], "push")
        shell.assert_any_call(device, "ksud", "profile", "set", "/data/local/tmp/morphe-profile-com.example.app.json")


class ScriptTests(unittest.TestCase):
    def test_script_checks_version_and_mounts(self):
        script = morphe.mount_script()
        self.assertTrue(script.startswith("#!/system/bin/sh"))
        self.assertIn("/data/adb/morphe/*.apk", script)
        self.assertIn('[ "$want" = "$have" ] || continue', script)
        self.assertIn('mount -o bind "$apk" "$base"', script)
        self.assertNotIn("{", script.replace("${", ""))


class ReconcileTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        (Path(self.dir) / "base.apk").write_bytes(b"patched")
        self.app = {"version": "2.0", "stockFormat": "apk", "dir": self.dir}
        self.digest = morphe.sha256(Path(self.dir) / "base.apk")

    def run_plan(self, version, stored, mounted, keeps=True):
        device = mock.Mock()
        with mock.patch.multiple(
            morphe,
            installed=mock.Mock(return_value=version),
            stored_digest=mock.Mock(return_value=stored),
            mounted_digest=mock.Mock(return_value=mounted),
            base_path=mock.Mock(return_value="/data/app/x/base.apk"),
            profile=mock.Mock(return_value={}),
            keeps_mounts=mock.Mock(return_value=keeps),
        ):
            return morphe.reconcile_app(device, "com.example.app", self.app, False, True)

    def test_match(self):
        self.assertFalse(self.run_plan("2.0", self.digest, self.digest))

    def test_wrong_version_plans_install_and_stops(self):
        self.assertTrue(self.run_plan("3.0", self.digest, self.digest))

    def test_unmounted_is_pending(self):
        self.assertTrue(self.run_plan("2.0", self.digest, "other"))

    def test_profile_is_pending(self):
        self.assertTrue(self.run_plan("2.0", self.digest, self.digest, keeps=False))


class InstallModeTests(unittest.TestCase):
    signing = {"keystore": "/run/agenix/morphe.jks", "passwordFile": "/run/agenix/morphe-pass"}

    def write(self, data):
        path = Path(tempfile.mkdtemp()) / "m.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_mount_is_the_default_mode(self):
        mode, signing, _ = morphe.load_manifest(self.write({"apps": {}}))
        self.assertEqual((mode, signing), ("mount", None))

    def test_install_needs_signing(self):
        with self.assertRaisesRegex(ValueError, "signing"):
            morphe.load_manifest(self.write({"apps": {}, "mode": "install"}))

    def test_install_accepts_replace_stock(self):
        app = {"version": "1", "stockFormat": "apk", "dir": "/x", "replaceStock": True}
        mode, _, apps = morphe.load_manifest(self.write({"apps": {"com.example.app": app}, "mode": "install", "signing": self.signing}))
        self.assertEqual(mode, "install")
        self.assertTrue(apps["com.example.app"]["replaceStock"])

    def test_apksigner_key_args(self):
        self.assertEqual(
            morphe.apksigner_key({**self.signing, "alias": "morphe"}),
            ["--ks", "/run/agenix/morphe.jks", "--ks-pass", "file:/run/agenix/morphe-pass", "--ks-key-alias", "morphe"],
        )

    def test_unsigned_set_swaps_the_base(self):
        for fmt, base in (("apkm", "base.apk"), ("xapk", "com.example.app.apk")):
            directory = tempfile.mkdtemp()
            (Path(directory) / "base.apk").write_bytes(b"patched")
            with zipfile.ZipFile(Path(directory) / f"stock.{fmt}", "w") as archive:
                archive.writestr(base, b"stock")
                archive.writestr("split_config.arm64_v8a.apk", b"split")
            out = tempfile.mkdtemp()
            apks = morphe.unsigned_set("com.example.app", {"dir": directory, "stockFormat": fmt}, out)
            self.assertIn(Path(directory) / "base.apk", apks)
            self.assertIn(Path(out) / "split_config.arm64_v8a.apk", apks)
            self.assertEqual(len(apks), 2)

    def plan(self, version, theirs, mark, replace=False, apply=False):
        directory = tempfile.mkdtemp()
        (Path(directory) / "base.apk").write_bytes(b"patched")
        app = {"version": "2.0", "stockFormat": "apk", "dir": directory, "replaceStock": replace}
        device = mock.Mock()
        with mock.patch.multiple(
            morphe,
            sign=mock.Mock(return_value=[Path(directory) / "base.apk"]),
            cert_digest=mock.Mock(return_value="ours"),
            installed=mock.Mock(return_value=version),
            installed_cert=mock.Mock(return_value=theirs),
            marker=mock.Mock(return_value=mark),
        ):
            want = morphe.sha256(Path(directory) / "base.apk")
            return morphe.reconcile_install(device, "com.example.app", app, self.signing, apply), want, device

    def test_install_match(self):
        directory = tempfile.mkdtemp()
        (Path(directory) / "base.apk").write_bytes(b"patched")
        want = morphe.sha256(Path(directory) / "base.apk")
        pending, _, _ = self.plan("2.0", "ours", want)
        self.assertFalse(pending)

    def test_stale_marker_reinstalls(self):
        pending, _, device = self.plan("2.0", "ours", "old")
        self.assertTrue(pending)
        device.adb.assert_not_called()

    def test_other_signer_without_replace_refuses_on_apply(self):
        with self.assertRaisesRegex(RuntimeError, "replaceStock"):
            self.plan("1.0", "google", None, apply=True)

    def test_other_signer_with_replace_uninstalls_first(self):
        directory = tempfile.mkdtemp()
        (Path(directory) / "base.apk").write_bytes(b"patched")
        app = {"version": "2.0", "stockFormat": "apk", "dir": directory, "replaceStock": True}
        device = mock.Mock()
        with mock.patch.multiple(
            morphe,
            sign=mock.Mock(return_value=[Path(directory) / "base.apk"]),
            cert_digest=mock.Mock(return_value="ours"),
            installed=mock.Mock(side_effect=["1.0", "2.0"]),
            installed_cert=mock.Mock(return_value="google"),
            marker=mock.Mock(return_value=None),
        ):
            self.assertTrue(morphe.reconcile_install(device, "com.example.app", app, self.signing, True))
        calls = [c.args for c in device.adb.call_args_list]
        self.assertEqual(calls[0], ("uninstall", "com.example.app"))
        self.assertEqual(calls[1][0], "install-multiple")


if __name__ == "__main__":
    unittest.main()
