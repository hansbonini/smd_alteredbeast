"""Mega Drive compression codecs.

A registry of the eighty compression formats documented in the codec catalog,
with decoders and encoders for the implemented subset. Every codec that is not
implemented stays visible in the catalog and raises CodecNotImplemented when
called, so an unsupported format is never silently treated as pass-through.

Public API::

    from tools.codecs import decode, encode, roundtrip, get, all_codecs, report

    compressed = encode("kosinski", data)
    assert decode("kosinski", compressed) == data
"""

from tools.common import first_difference, parse_hex, show_hex

from .common import (CodecError, CodecNotFound, CodecNotImplemented,
                     DecodeError, EncodeError)
from .registry import Codec, Registry, REGISTRY


def get(name):
    """Return the Codec registered under name or an accepted alias."""
    return REGISTRY.get(name)


def decode(name, data, return_consumed=False, **options):
    """Decompress data with the named codec.

    With return_consumed=True return (output, consumed): consumed is the
    stream length, the shortest prefix of data that decodes to the same
    output. Unbounded codecs (Codec.bounded is False) refuse it. `options`
    are the codec's own parameters (e.g. ``base`` for delta-enigma); a codec
    refuses any it does not take.
    """
    return REGISTRY.decode(name, data, return_consumed, **options)


def encode(name, data):
    """Compress data with the named codec.

    Raises CodecNotImplemented for a codec that has no encoder. Encoders are
    conservative: they guarantee a byte-exact round trip, not good compression.
    """
    return REGISTRY.encode(name, data)


def roundtrip(name, data):
    """Encode then decode, returning the decoded bytes."""
    return REGISTRY.roundtrip(name, data)


def all_codecs():
    """Return every Codec in the catalog, sorted by name."""
    return REGISTRY.all()


def names():
    """Return every registered codec name, sorted."""
    return REGISTRY.names()


def report():
    """Return a coverage report as a plain dictionary."""
    return REGISTRY.report()


__all__ = [
    "Codec", "Registry", "REGISTRY", "CodecError", "CodecNotFound",
    "CodecNotImplemented", "DecodeError", "EncodeError",
    "first_difference", "show_hex", "parse_hex",
    "get", "decode", "encode", "roundtrip", "all_codecs", "names", "report",
]
