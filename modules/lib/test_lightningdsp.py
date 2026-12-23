import io
import tarfile
import unittest
import xml.etree.ElementTree as ET

import lightningdsp


class LightningDspTests(unittest.TestCase):
    def test_validate_manifest_rejects_unknown_active_preset(self):
        manifest = {
            "package": "com.lightning.dsp",
            "settings": {},
            "activePreset": "Missing",
            "dsp": {},
            "presets": {},
            "prunePresets": False,
        }
        with self.assertRaises(ValueError):
            lightningdsp.validate_manifest(manifest)

    def test_build_preset_tar_is_deterministic_and_uses_float_types(self):
        stores = {
            "dsp_output_control": {
                "output_postgain": 15,
                "limiter_threshold": -0.1,
                "limiter_release": 47.01352,
            },
            "dsp_equalizer": {
                "eq_enable": True,
                "eq_filter_type": "0",
            },
        }
        tar_a = lightningdsp.build_preset_tar("com.lightning.dsp", stores)
        tar_b = lightningdsp.build_preset_tar("com.lightning.dsp", stores)
        self.assertEqual(tar_a, tar_b)

        with tarfile.open(fileobj=io.BytesIO(tar_a), mode="r:") as tf:
            names = tf.getnames()
            self.assertEqual(names, ["dsp_equalizer.xml", "dsp_output_control.xml", "metadata"])
            meta = tf.extractfile("metadata").read().decode("utf-8")
            self.assertIn("app_flavor=rootFullRelease", meta)
            out_xml = ET.fromstring(tf.extractfile("dsp_output_control.xml").read())
            postgain = out_xml.find("./float[@name='output_postgain']")
            self.assertIsNotNone(postgain)
            self.assertEqual(float(postgain.get("value")), 15.0)

    def test_effective_dsp_stores_overlays_explicit_dsp_on_active_preset(self):
        manifest = {
            "package": "com.lightning.dsp",
            "activePreset": "Voice",
            "presets": {
                "Voice": {
                    "dsp_output_control": {"output_postgain": 15.0, "limiter_threshold": -0.1},
                }
            },
            "dsp": {
                "dsp_output_control": {"output_postgain": 12.0},
            },
        }
        eff = lightningdsp.effective_dsp_stores(manifest)
        self.assertEqual(eff["dsp_output_control"]["output_postgain"], 12.0)
        self.assertEqual(eff["dsp_output_control"]["limiter_threshold"], -0.1)


if __name__ == "__main__":
    unittest.main()
