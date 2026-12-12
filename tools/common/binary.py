"""Byte-string helpers used across the tool families."""

import hashlib


def first_difference(left, right):
    """Offset of the first differing byte, or None when both are equal."""
    limit = min(len(left), len(right))
    for index in range(limit):
        if left[index] != right[index]:
            return index
    return limit if len(left) != len(right) else None


def show_hex(data):
    """Upper-case hex with no separators."""
    return "".join(format(byte, "02X") for byte in data)


def parse_hex(text):
    """Bytes from hex text; whitespace is ignored."""
    return bytes.fromhex("".join(text.split()))


def sha1(data, *, upper=True):
    digest = hashlib.sha1(data).hexdigest()
    return digest.upper() if upper else digest


def find_all(data, needle):
    """Every offset where `needle` occurs in `data`, overlaps included."""
    if not needle:
        return []
    offsets = []
    index = data.find(needle)
    while index >= 0:
        offsets.append(index)
        index = data.find(needle, index + 1)
    return offsets
