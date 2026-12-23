"""AndroidX Preferences DataStore (PreferenceMap) merge that keeps unknown fields.

The on-disk format is proto2 PreferenceMap from androidx.datastore.preferences:
each map entry is field 1, a length-delimited pair of key (field 1) and Value
(field 2). Value is a oneof: boolean, float, integer, long, string, string_set,
double, bytes. Entries this module does not mention are copied as raw bytes,
including unknown wire types and extra Value fields, so app state is kept.
"""

import struct

from rikkahub import fields, message, read_varint, varint

INT32_MIN, INT32_MAX = -2**31, 2**31 - 1
INT64_MIN, INT64_MAX = -2**63, 2**63 - 1


def u64(n):
    return n & ((1 << 64) - 1)


def signed(n, bits):
    n &= (1 << bits) - 1
    sign = 1 << (bits - 1)
    return n - (1 << bits) if n >= sign else n


def varint_field(field, value):
    return varint(field << 3) + varint(value)


def fixed32(field, bits):
    return varint((field << 3) | 5) + struct.pack("<I", bits)


def fixed64(field, bits):
    return varint((field << 3) | 1) + struct.pack("<Q", bits)


def encode_value(value):
    if isinstance(value, bool):
        return varint_field(1, int(value))
    if isinstance(value, float):
        return fixed32(2, struct.unpack("<I", struct.pack("<f", value))[0])
    if isinstance(value, int):
        if not INT64_MIN <= value <= INT64_MAX:
            raise ValueError("integer does not fit in proto int64")
        field = 3 if INT32_MIN <= value <= INT32_MAX else 4
        return varint_field(field, u64(value))
    if isinstance(value, str):
        return message(5, value.encode())
    if isinstance(value, (list, tuple, set, frozenset)):
        strings = list(value)
        if any(not isinstance(item, str) for item in strings):
            raise ValueError("string set values must be strings")
        return message(6, b"".join(message(1, item.encode()) for item in strings))
    if isinstance(value, bytes):
        return message(8, value)
    raise ValueError(f"unsupported DataStore type {type(value).__name__}")


def _varint_from_raw(raw):
    tag, pos = read_varint(raw, 0)
    if (tag & 7) != 0:
        raise ValueError("expected varint wire")
    value, _ = read_varint(raw, pos)
    return value


def _fixed_from_raw(raw, size):
    tag, pos = read_varint(raw, 0)
    wire = tag & 7
    if size == 4 and wire != 5 or size == 8 and wire != 1:
        raise ValueError(f"expected fixed{size * 8} wire")
    chunk = raw[pos:pos + size]
    if len(chunk) != size:
        raise ValueError("truncated DataStore fixed field")
    return struct.unpack("<I" if size == 4 else "<Q", chunk)[0]


def decode_value(data):
    """Return a Python value for a known Value oneof, else None (keep raw)."""
    parsed = list(fields(data))
    known = [(number, payload, raw) for number, payload, raw in parsed if number in range(1, 9)]
    if len(known) != 1:
        return None
    number, payload, raw = known[0]
    if number == 1:
        return bool(_varint_from_raw(raw))
    if number == 2:
        return struct.unpack("<f", struct.pack("<I", _fixed_from_raw(raw, 4)))[0]
    if number == 3:
        return signed(_varint_from_raw(raw), 32)
    if number == 4:
        return signed(_varint_from_raw(raw), 64)
    if number == 5:
        return None if payload is None else payload.decode()
    if number == 6:
        if payload is None:
            return None
        return [item.decode() for n, item, _ in fields(payload) if n == 1 and item is not None]
    if number == 7:
        return struct.unpack("<d", struct.pack("<Q", _fixed_from_raw(raw, 8)))[0]
    if number == 8:
        return payload
    return None


def _same(current, wanted):
    if isinstance(wanted, (list, tuple, set, frozenset)):
        return isinstance(current, (list, tuple, set, frozenset)) and list(current) == list(wanted)
    if isinstance(wanted, float):
        return isinstance(current, float) and current == wanted
    return current == wanted


def entries(data):
    """Yield (key, decoded_value_or_None, raw_entry_bytes) for PreferenceMap field 1."""
    for number, payload, raw in fields(data):
        if number != 1:
            yield None, None, raw
            continue
        if payload is None:
            raise ValueError("PreferenceMap entry is not a message")
        key = None
        value = None
        for inner, inner_payload, _ in fields(payload):
            if inner == 1 and inner_payload is not None:
                key = inner_payload.decode()
            elif inner == 2 and inner_payload is not None:
                value = inner_payload
        yield key, decode_value(value) if value is not None else None, raw


def encode_entry(key, value):
    return message(1, message(1, key.encode()) + message(2, encode_value(value)))


def merge(data, values):
    """Return (changed keys, new PreferenceMap bytes) with `values` set and every other entry kept."""
    remaining = dict(values)
    changed = []
    result = []
    for key, current, raw in entries(data):
        if key is None or key not in remaining:
            result.append(raw)
            continue
        wanted = remaining.pop(key)
        if current is not None and _same(current, wanted):
            result.append(raw)
            continue
        changed.append(key)
        result.append(encode_entry(key, wanted))
    for key, wanted in remaining.items():
        changed.append(key)
        result.append(encode_entry(key, wanted))
    return changed, b"".join(result)


def get(data, key, default=None):
    for name, value, _ in entries(data):
        if name == key:
            return value
    return default
