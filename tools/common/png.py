"""Minimal deterministic PNG writer and reader (no external dependencies).

Writes eight-bit RGB and indexed images; reads indexed (1, 2, 4, 8 bit) and
eight-bit RGB/RGBA images, non-interlaced.
"""
from __future__ import annotations

import struct
import zlib
from dataclasses import dataclass, field

from .errors import FormatError

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _chunk(kind, payload):
    body = kind + payload
    return (struct.pack(">I", len(payload)) + body
            + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))


def _text_chunks(text):
    return b"".join(
        _chunk(b"tEXt", key.encode("latin-1") + b"\x00"
               + text[key].encode("latin-1"))
        for key in sorted(text or {}))


def write_png(width, height, scanlines, text=None):
    """Eight-bit RGB PNG from `height` rows of `width * 3` bytes each.

    `text` maps keys to `tEXt` chunks written in sorted key order."""
    raw = b"".join(b"\x00" + bytes(line) for line in scanlines)
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (PNG_SIGNATURE
            + _chunk(b"IHDR", header)
            + _text_chunks(text)
            + _chunk(b"IDAT", zlib.compress(raw, 9))
            + _chunk(b"IEND", b""))


def write_indexed_png(width, height, rows, palette, text=None):
    """Eight-bit indexed PNG; `tEXt` chunks are written in sorted key order."""
    raw = b"".join(b"\x00" + bytes(row) for row in rows)
    header = struct.pack(">IIBBBBB", width, height, 8, 3, 0, 0, 0)
    plte = b"".join(bytes(colour) for colour in palette)
    out = PNG_SIGNATURE + _chunk(b"IHDR", header) + _chunk(b"PLTE", plte)
    out += _text_chunks(text)
    return (out + _chunk(b"IDAT", zlib.compress(raw, 9))
            + _chunk(b"IEND", b""))


@dataclass
class Png:
    """Decoded PNG: palette indices when `indexed`, else (r, g, b) tuples."""
    width: int
    height: int
    indexed: bool
    rows: list
    palette: list = field(default_factory=list)
    text: dict = field(default_factory=dict)


def _unfilter(data, height, stride, bpp):
    rows = []
    prev = bytearray(stride)
    pos = 0
    for _ in range(height):
        ftype = data[pos]
        line = bytearray(data[pos + 1:pos + 1 + stride])
        pos += 1 + stride
        if ftype > 4:
            raise FormatError(f"PNG: unknown filter type {ftype}")
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if ftype == 1:
                pred = a
            elif ftype == 2:
                pred = b
            elif ftype == 3:
                pred = (a + b) >> 1
            elif ftype == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
            else:
                pred = 0
            line[i] = (line[i] + pred) & 0xFF
        rows.append(line)
        prev = line
    return rows


def read_png(blob):
    """Decode a non-interlaced indexed or eight-bit RGB/RGBA PNG."""
    if blob[:8] != PNG_SIGNATURE:
        raise FormatError("PNG: bad signature")
    pos = 8
    header = None
    palette = []
    text = {}
    idat = bytearray()
    ended = False
    while pos + 12 <= len(blob):
        length = struct.unpack(">I", blob[pos:pos + 4])[0]
        kind = blob[pos + 4:pos + 8]
        payload = blob[pos + 8:pos + 8 + length]
        crc_bytes = blob[pos + 8 + length:pos + 12 + length]
        if len(payload) != length or len(crc_bytes) != 4:
            raise FormatError("PNG: truncated chunk")
        if struct.unpack(">I", crc_bytes)[0] != (
                zlib.crc32(kind + payload) & 0xFFFFFFFF):
            raise FormatError(f"PNG: bad CRC in {kind.decode('latin-1')}")
        pos += 12 + length
        if kind == b"IHDR":
            if length != 13:
                raise FormatError(f"PNG: IHDR is {length} bytes, not 13")
            header = struct.unpack(">IIBBBBB", payload)
        elif kind == b"PLTE":
            palette = [tuple(payload[i:i + 3])
                       for i in range(0, len(payload) - 2, 3)]
        elif kind == b"tEXt" and b"\x00" in payload:
            key, _, value = payload.partition(b"\x00")
            text[key.decode("latin-1")] = value.decode("latin-1")
        elif kind == b"IDAT":
            idat += payload
        elif kind == b"IEND":
            ended = True
            break
    if header is None or not ended or not idat:
        raise FormatError("PNG: missing IHDR, IDAT or IEND")
    width, height, depth, ctype, _comp, _filt, interlace = header
    if interlace:
        raise FormatError("PNG: interlaced images are not supported")
    if ctype == 3 and depth in (1, 2, 4, 8):
        bits, bpp = depth, 1
    elif ctype in (2, 6) and depth == 8:
        channels = 3 if ctype == 2 else 4
        bits, bpp = 8 * channels, channels
    elif depth == 16:
        raise FormatError("PNG: 16-bit images are not supported")
    elif ctype in (0, 4):
        raise FormatError("PNG: greyscale images are not supported; "
                          "use an indexed or RGB image")
    else:
        raise FormatError(f"PNG: unsupported colour type {ctype} "
                          f"at depth {depth}")
    stride = (width * bits + 7) // 8
    try:
        data = zlib.decompress(bytes(idat))
    except zlib.error as error:
        raise FormatError(f"PNG: bad IDAT data ({error})") from None
    if len(data) < height * (1 + stride):
        raise FormatError("PNG: truncated image data")
    lines = _unfilter(data, height, stride, bpp)
    rows = []
    if ctype == 3:
        if not palette:
            raise FormatError("PNG: indexed image without PLTE")
        mask = (1 << depth) - 1
        for line in lines:
            rows.append([(line[(x * depth) >> 3]
                          >> (8 - depth - ((x * depth) & 7))) & mask
                         for x in range(width)])
        return Png(width, height, True, rows, palette, text)
    for line in lines:
        rows.append([tuple(line[x * bpp:x * bpp + 3]) for x in range(width)])
    return Png(width, height, False, rows, palette, text)
