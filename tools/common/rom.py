"""Mega Drive ROM image: loading, header fields and checksum.

Field offsets follow docs/splitter/rom-and-header.md. The checksum is the
sixteen-bit sum of all big-endian words from offset $200 to the end of the
image; repair rewrites only the checksum word.
"""

from pathlib import Path

from .errors import FormatError

HEADER_OFFSETS = (
    ("system", 0x100, 0x110),
    ("copyright", 0x110, 0x120),
    ("domestic", 0x120, 0x150),
    ("overseas", 0x150, 0x180),
    ("serial_type", 0x180, 0x182),
    ("serial", 0x182, 0x18E),
    ("checksum", 0x18E, 0x190),
    ("device", 0x190, 0x1A0),
    ("rom_start", 0x1A0, 0x1A4),
    ("rom_end", 0x1A4, 0x1A8),
    ("ram_start", 0x1A8, 0x1AC),
    ("ram_end", 0x1AC, 0x1B0),
    ("sram", 0x1B0, 0x1BC),
    ("notes", 0x1BC, 0x1F0),
    ("region", 0x1F0, 0x200),
)
_NUMERIC_FIELDS = ("checksum", "rom_start", "rom_end", "ram_start", "ram_end")

CHECKSUM_OFFSET = 0x18E
CHECKSUM_START = 0x200

_REGION_OLD = set("JUE")
_REGION_NEW = set("0123456789ABCDEF")


# -- loading ----------------------------------------------------------------

def deinterleave(data):
    """Undo the sixteen-kilobyte half-swap of an interleaved (SMD) container."""
    if len(data) < 512:
        raise FormatError("interleaved image too small")
    source = data[512:]
    out = bytearray(len(source))
    for base in range(0, len(source) - 0x3FFF, 0x4000):
        for j in range(0x2000):
            out[base + j] = source[base + 0x2000 + j]
            out[base + 0x2000 + j] = source[base + j]
    return bytes(out)


def load_rom(path):
    """Read an image, undoing the interleaved container when present."""
    data = Path(path).read_bytes()
    if len(data) >= 512 and data[8] == 0xAA and data[9] == 0xBB:
        data = deinterleave(data)
    return data


# -- header -----------------------------------------------------------------

def parse_header(data):
    """Header fields as a dict; empty when the image is too small."""
    if len(data) < 0x200:
        return {}
    header = {}
    for name, start, end in HEADER_OFFSETS:
        chunk = data[start:end]
        if name in _NUMERIC_FIELDS:
            header[name] = int.from_bytes(chunk, "big")
        else:
            header[name] = "".join(
                chr(byte) if 32 <= byte < 127 else " "
                for byte in chunk).rstrip()
    return header


def initial_pc(data):
    return int.from_bytes(data[4:8], "big") if len(data) >= 8 else 0


# -- checksum ---------------------------------------------------------------

def compute_checksum(rom):
    total = 0
    for index in range(CHECKSUM_START, len(rom) - 1, 2):
        total += (rom[index] << 8) | rom[index + 1]
    return total & 0xFFFF


def read_checksum(rom):
    if len(rom) < CHECKSUM_OFFSET + 2:
        return 0
    return (rom[CHECKSUM_OFFSET] << 8) | rom[CHECKSUM_OFFSET + 1]


def repair_checksum(rom):
    """Return a copy with the checksum word written at its header offset."""
    if len(rom) < CHECKSUM_OFFSET + 2:
        raise FormatError("image too small for a checksum")
    value = compute_checksum(rom)
    out = bytearray(rom)
    out[CHECKSUM_OFFSET] = value >> 8
    out[CHECKSUM_OFFSET + 1] = value & 0xFF
    return bytes(out)


def verify_checksum(rom):
    return read_checksum(rom) == compute_checksum(rom)


# -- validation -------------------------------------------------------------

def validate_header(data):
    """List of problems found in the ROM header (empty when it is sound)."""
    if len(data) < 0x200:
        return ["image too small for a header"]
    problems = []
    if len(data) & 1:
        problems.append("image size is odd")
    header = parse_header(data)
    system = data[0x100:0x110]
    if not (system.startswith(b"SEGA") or system[1:5] == b"SEGA"):
        problems.append("system name does not begin with SEGA "
                        "(TMSS consoles check it before booting)")
    if not header.get("copyright", "").strip():
        problems.append("missing copyright")
    if not verify_checksum(data):
        problems.append("checksum mismatch: header $%04X, computed $%04X"
                        % (read_checksum(data), compute_checksum(data)))
    if header.get("rom_start", 0) != 0:
        problems.append("ROM start is $%X, not 0" % header["rom_start"])
    rom_end = header.get("rom_end", 0)
    if rom_end + 1 != len(data):
        problems.append("ROM end $%X does not match the image size $%X"
                        % (rom_end, len(data)))
    codes = header.get("region", "").strip()[:3].replace(" ", "")
    if not codes:
        problems.append("missing region code")
    elif not (set(codes) <= _REGION_OLD or (len(codes) == 1 and codes in _REGION_NEW)):
        problems.append("region code %r is neither J/U/E letters nor one hex digit" % codes)
    return problems
