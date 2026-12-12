"""Code/data log (CDL) map format shared by the emulator and the disassembler.

One flag byte per ROM byte, then one per Z80 address. Flags are additive.
`EXECUTED` marks the first byte of each executed instruction only (the CPU hook
reports the PC), so executed bytes are instruction starts. Data reads and
writes mark every byte of the access width.
"""

from pathlib import Path

from .errors import FormatError

CDL_MAGIC = b"CDL1"
CDL_ROM_EXECUTED = 0x01
CDL_ROM_DATA_READ = 0x02
CDL_ROM_DATA_WRITE = 0x04
CDL_Z80_EXECUTED = 0x08
Z80_SPACE = 0x10000

FLAG_NAMES = {
    CDL_ROM_EXECUTED: "code",
    CDL_ROM_DATA_READ: "data",
    CDL_ROM_DATA_WRITE: "write",
    CDL_Z80_EXECUTED: "z80_code",
}


def pack_cdl(rom_flags, z80_flags):
    return (CDL_MAGIC + len(rom_flags).to_bytes(4, "little")
            + bytes(rom_flags) + bytes(z80_flags))


def unpack_cdl(data):
    """(rom flags, z80 flags) as bytearrays."""
    if len(data) < 8 or data[:4] != CDL_MAGIC:
        raise FormatError("not a CDL1 map")
    size = int.from_bytes(data[4:8], "little")
    if len(data) != 8 + size + Z80_SPACE:
        raise FormatError("truncated CDL map")
    return bytearray(data[8:8 + size]), bytearray(data[8 + size:])


def read_cdl(path):
    return unpack_cdl(Path(path).read_bytes())


def flag_runs(flags, predicate, min_length=1):
    """(start, end) runs of consecutive bytes where `predicate(flag)` holds."""
    result = []
    start = None
    for index, value in enumerate(flags):
        hit = predicate(value)
        if hit and start is None:
            start = index
        elif not hit and start is not None:
            if index - start >= min_length:
                result.append((start, index))
            start = None
    if start is not None and len(flags) - start >= min_length:
        result.append((start, len(flags)))
    return result
