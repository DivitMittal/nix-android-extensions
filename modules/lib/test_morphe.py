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


if __name__ == "__main__":
    unittest.main()
