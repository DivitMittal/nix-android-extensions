"""Device-free checks for the Preferences DataStore merge helper."""

import unittest

import datastore
from rikkahub import message, varint


def store(**values):
    return b"".join(datastore.encode_entry(key, value) for key, value in values.items())


class EncodeDecodeTests(unittest.TestCase):
    def test_boolean_round_trip(self):
        encoded = datastore.encode_value(True)
        self.assertEqual(encoded, varint(1 << 3) + varint(1))
        self.assertTrue(datastore.decode_value(encoded))
        self.assertFalse(datastore.decode_value(datastore.encode_value(False)))

    def test_int_uses_proto2_int32(self):
        self.assertEqual(datastore.encode_value(97), varint(3 << 3) + varint(97))
        self.assertEqual(datastore.decode_value(datastore.encode_value(97)), 97)
        encoded_neg = datastore.encode_value(-1)
        self.assertEqual(encoded_neg, varint(3 << 3) + varint((1 << 64) - 1))
        self.assertEqual(datastore.decode_value(encoded_neg), -1)
        self.assertNotEqual(encoded_neg, varint(3 << 3) + varint(1))

    def test_int_outside_int32_uses_int64(self):
        value = 2**31
        encoded = datastore.encode_value(value)
        self.assertEqual(encoded, varint(4 << 3) + varint(value))
        self.assertEqual(datastore.decode_value(encoded), value)
        self.assertEqual(datastore.decode_value(datastore.encode_value(-2**31 - 1)), -2**31 - 1)

    def test_float_round_trip(self):
        self.assertEqual(datastore.decode_value(datastore.encode_value(56.0)), 56.0)

    def test_string_set_round_trip(self):
        self.assertEqual(datastore.decode_value(datastore.encode_value(["a", "b"])), ["a", "b"])


class MergeTests(unittest.TestCase):
    def test_merge_keeps_other_keys_and_is_idempotent(self):
        original = store(other="x", service_enabled=False)
        changed, merged = datastore.merge(original, {"service_enabled": True})
        self.assertEqual(changed, ["service_enabled"])
        self.assertEqual(datastore.get(merged, "other"), "x")
        self.assertTrue(datastore.get(merged, "service_enabled"))
        self.assertEqual(datastore.merge(merged, {"service_enabled": True})[0], [])

    def test_unknown_fields_are_copied_raw(self):
        extra = varint((9 << 3) | 2) + varint(3) + b"abc"
        original = extra + store(service_enabled=False)
        _, merged = datastore.merge(original, {"service_enabled": True})
        self.assertTrue(merged.startswith(extra))
        self.assertTrue(datastore.get(merged, "service_enabled"))

    def test_unrecognized_value_oneof_is_kept_until_replaced(self):
        unknown_value = message(1, message(1, b"mystery") + message(2, varint((12 << 3) | 2) + varint(2) + b"??"))
        original = unknown_value + store(service_enabled=False)
        _, merged = datastore.merge(original, {"service_enabled": True})
        self.assertTrue(merged.startswith(unknown_value))
        _, replaced = datastore.merge(original, {"mystery": True})
        self.assertTrue(datastore.get(replaced, "mystery"))


if __name__ == "__main__":
    unittest.main()
