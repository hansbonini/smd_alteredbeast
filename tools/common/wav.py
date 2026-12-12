"""RIFF WAV container for linear PCM.

The sample bytes are copied unchanged in both directions. Eight-bit samples
are unsigned (silence is $80); sixteen-bit samples are signed little-endian.
"""

from .errors import FormatError


def write_wav(samples, rate, *, channels=1, sample_width=1):
    if rate <= 0:
        raise FormatError("sample rate must be positive")
    data = bytes(samples)
    block = channels * sample_width
    if len(data) % block:
        raise FormatError("sample data is not whole %d-byte frames" % block)
    header = bytearray(44)
    header[0:4] = b"RIFF"
    header[4:8] = (36 + len(data)).to_bytes(4, "little")
    header[8:12] = b"WAVE"
    header[12:16] = b"fmt "
    header[16:20] = (16).to_bytes(4, "little")
    header[20:22] = (1).to_bytes(2, "little")
    header[22:24] = channels.to_bytes(2, "little")
    header[24:28] = rate.to_bytes(4, "little")
    header[28:32] = (rate * block).to_bytes(4, "little")
    header[32:34] = block.to_bytes(2, "little")
    header[34:36] = (sample_width * 8).to_bytes(2, "little")
    header[36:40] = b"data"
    header[40:44] = len(data).to_bytes(4, "little")
    return bytes(header) + data


def read_wav(blob, *, channels=1, sample_width=1):
    """(sample bytes, rate) from a canonical 44-byte-header WAV of the given shape."""
    if len(blob) < 44 or blob[0:4] != b"RIFF" or blob[8:12] != b"WAVE":
        raise FormatError("not a RIFF WAVE")
    rate = int.from_bytes(blob[24:28], "little")
    size = int.from_bytes(blob[40:44], "little")
    if len(blob) != 44 + size:
        raise FormatError("data size mismatch")
    if int.from_bytes(blob[22:24], "little") != channels:
        raise FormatError("expected %d channel(s)" % channels)
    if int.from_bytes(blob[34:36], "little") != sample_width * 8:
        raise FormatError("expected %d-bit samples" % (sample_width * 8))
    return bytes(blob[44:]), rate


def read_pcm_wav(blob):
    """(8-bit unsigned samples, rate) from a mono 8- or 16-bit PCM WAV as audio
    editors write it: chunks in any order, others ignored."""
    if len(blob) < 12 or blob[0:4] != b"RIFF" or blob[8:12] != b"WAVE":
        raise FormatError("not a RIFF WAVE")
    chunks, at = {}, 12
    while at + 8 <= len(blob):
        size = int.from_bytes(blob[at + 4:at + 8], "little")
        chunks.setdefault(bytes(blob[at:at + 4]), bytes(blob[at + 8:at + 8 + size]))
        at += 8 + size + size % 2
    form, data = chunks.get(b"fmt ", b""), chunks.get(b"data")
    if len(form) < 16 or data is None:
        raise FormatError("a WAV needs its fmt and data chunks")
    kind, channels = (int.from_bytes(form[i:i + 2], "little") for i in (0, 2))
    rate, bits = int.from_bytes(form[4:8], "little"), int.from_bytes(form[14:16], "little")
    if kind == 0xFFFE and len(form) >= 26:              # extensible: the real kind is inside
        kind = int.from_bytes(form[24:26], "little")
    if kind != 1 or bits not in (8, 16):
        raise FormatError("the WAV must be 8- or 16-bit PCM")
    if channels != 1:
        raise FormatError("the WAV must be mono, not %d channels" % channels)
    if bits == 16:                                      # the high byte, signed to unsigned
        data = bytes(high ^ 0x80 for high in data[1::2])
    return data, rate
