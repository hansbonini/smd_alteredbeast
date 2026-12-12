"""Editable asset kinds: tiles, tilemap and pcm.

Each kind turns decoded ROM bytes into a file an editor can open (an indexed
PNG, a raw ``.bin`` or a WAV) and back. Import never trusts file
hashes: callers compare the returned bytes with the original decoded bytes.
"""
from __future__ import annotations

from tools.common import (
    FormatError, decode_tiles, encode_tiles, read_pcm_wav, read_png, three_to_eight,
    unpack_colour, write_indexed_png, write_wav)

KINDS = ("tiles", "tilemap", "pcm")
EXTENSIONS = {"tiles": ".png", "tilemap": ".bin", "pcm": ".wav"}

TEXT_KEY = "segacode"
DEFAULT_WIDTH = 16


class AssetError(FormatError):
    """An asset cannot be exported or imported."""


def _check_kind(kind):
    if kind not in KINDS:
        raise AssetError("unknown asset kind %r" % (kind,))


def export_asset(kind, decoded, options, view=None):
    """Editable file bytes for `decoded`; `view` is 16 words for tiles."""
    _check_kind(kind)
    if kind == "tilemap":
        return bytes(decoded)
    if kind == "pcm":
        return write_wav(decoded, _rate(options))
    return _export_tiles(decoded, options, view)


def import_asset(kind, blob, options, original):
    """Decoded bytes from an edited file; `original` supplies fallbacks."""
    _check_kind(kind)
    if kind == "tilemap":
        return bytes(blob)
    if kind == "pcm":
        return _import_pcm(blob, _rate(options), original)
    return _import_tiles(blob, options, original)


def _rate(options):
    """Samples per second: what the player's loop takes, never a guess."""
    rate = options.get("rate")
    if not isinstance(rate, int) or rate < 1:
        raise AssetError("pcm: the option rate (samples per second) is required")
    return rate


def _import_pcm(blob, rate, original):
    """8-bit unsigned samples; the player's code fixes their number and rate."""
    try:
        samples, found = read_pcm_wav(blob)
    except FormatError as error:
        raise AssetError("pcm: %s" % error) from error
    if found != rate:
        raise AssetError("pcm: the WAV plays at %d Hz, not %d" % (found, rate))
    if len(samples) != len(original):
        raise AssetError("pcm: the WAV holds %d samples, not %d" % (len(samples), len(original)))
    return samples


def _text_field(text, key):
    """Value of `key` in a ``a=1;b=2`` text chunk, or None."""
    for part in (text or {}).get(TEXT_KEY, "").split(";"):
        name, _, value = part.partition("=")
        if name == key:
            return value
    return None


def _read(kind, blob):
    try:
        return read_png(blob)
    except AssetError:
        raise
    except FormatError as error:
        raise AssetError("%s: %s" % (kind, error)) from error


# tiles ---------------------------------------------------------------------

def _tiles_width(options):
    width = int(options.get("width", DEFAULT_WIDTH))
    if width < 1:
        raise AssetError("tiles: width must be at least 1")
    return width


def _export_tiles(decoded, options, view):
    width = _tiles_width(options)
    try:
        grids = decode_tiles(bytes(decoded), 4)
    except FormatError as error:
        raise AssetError("tiles: %s" % error) from error
    count = len(grids)
    rows_of_tiles = max(1, -(-count // width))
    rows = [bytearray(8 * width) for _ in range(8 * rows_of_tiles)]
    for number, grid in enumerate(grids):
        left = 8 * (number % width)
        top = 8 * (number // width)
        for y, line in enumerate(grid):
            rows[top + y][left:left + 8] = bytes(line)
    if view is None:
        palette = [(i * 17, i * 17, i * 17) for i in range(16)]
    else:
        palette = [tuple(three_to_eight(c) for c in unpack_colour(word))
                   for word in view]
    return write_indexed_png(8 * width, 8 * rows_of_tiles, rows, palette,
                             {TEXT_KEY: "tiles=%d" % count})


def _import_tiles(blob, options, original):
    png = _read("tiles", blob)
    if not png.indexed:
        raise AssetError("tiles: the PNG must be indexed (palette) colour")
    if png.width % 8 or png.height % 8:
        raise AssetError("tiles: the image size must be a multiple of 8")
    value = _text_field(png.text, "tiles")
    count = int(value) if value and value.isdigit() else len(original) // 32
    across = png.width // 8
    cells = across * (png.height // 8)
    if cells < count:
        raise AssetError("tiles: the image holds fewer than %d tiles" % count)

    def grid_of(number):
        left = 8 * (number % across)
        top = 8 * (number // across)
        return [list(png.rows[top + y][left:left + 8]) for y in range(8)]

    # Tiles drawn past the recorded count (a row added, a padding cell drawn)
    # are kept: the count runs to the last cell with any non-zero pixel.
    # Blank padding cells never add tiles.
    for number in range(cells - 1, count - 1, -1):
        if any(any(line) for line in grid_of(number)):
            count = number + 1
            break
    grids = []
    for number in range(count):
        grid = grid_of(number)
        if any(index > 15 for line in grid for index in line):
            raise AssetError("tiles: pixel index above 15")
        grids.append(grid)
    return encode_tiles(grids, 4)
