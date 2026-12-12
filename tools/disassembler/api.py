"""Stable public API for the 68000 and Z80 disassembler.

One selector chooses the backend; one decoder produces structured records; the
human listing and the machine-readable records come from the same objects.
"""
from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Any

from tools.common import ToolError

try:  # package import
    from . import disassembler as d
    from .records import DecodedInstruction, format_line, make_record, to_dict
except ImportError:  # pragma: no cover - direct script import
    import disassembler as d
    from records import DecodedInstruction, format_line, make_record, to_dict


#: Accepted selector spellings. The first backend is the documented default.
CPU_ALIASES = {
    "68k": "m68k",
    "68000": "m68k",
    "m68k": "m68k",
    "z80": "z80",
}
DEFAULT_CPU = "m68k"


class DisassemblerError(ToolError, ValueError):
    """Raised for an unknown selector, an invalid range, or bad input."""


def select_backend(cpu: str) -> str:
    """Resolve a selector alias, rejecting unknown values by name."""
    key = cpu.strip().lower()
    if key not in CPU_ALIASES:
        raise DisassemblerError(
            f"unknown cpu {cpu!r}; accepted values: {', '.join(sorted(CPU_ALIASES))}"
        )
    return CPU_ALIASES[key]


def list_backends() -> tuple[str, ...]:
    return ("m68k", "z80")


@dataclass(frozen=True)
class DecodeResult:
    records: tuple[DecodedInstruction, ...]
    backend: str
    start_address: int
    coverage: int
    trailing: bytes
    trailing_address: int

    def lines(self) -> list[str]:
        """Human listing. Trailing bytes are emitted as an explicit data line."""
        result = [format_line(record) for record in self.records]
        if self.trailing:
            result.append(self.undecoded_line())
        return result

    def undecoded_line(self) -> str:
        raw = " ".join(f"{b:02X}" for b in self.trailing)
        directive = "DC.W" if self.backend == "m68k" else "db"
        return f"{self.trailing_address:08X}: {raw}  {directive} (undecoded)"

    def to_dicts(self) -> list[dict[str, Any]]:
        result = [to_dict(record) for record in self.records]
        if self.trailing:
            result.append({
                "address": self.trailing_address,
                "raw_bytes": [b for b in self.trailing],
                "length": len(self.trailing),
                "mnemonic": "DC.W" if self.backend == "m68k" else "db",
                "operands": "",
                "target": None,
                "flow": "undecoded",
                "stop": False,
                "flags": ["undecodable"],
                "backend": self.backend,
            })
        return result


def _canonical(record: DecodedInstruction, backend: str) -> bool:
    """True when the record's text assembles back to exactly its bytes.

    The decoder accepts encodings the CPU rejects or that have a shorter
    canonical twin: on the 68000 reserved address modes, MOVEQ with bit 8 set,
    byte immediates with a non-zero high byte, brief extension words with
    reserved bits; on the Z80 a DD/FD prefix on an instruction that does not
    use HL, ED mirrors such as `ED 4C` (neg) and `ED 63` (ld (nn),hl).
    Re-encoding the printed text with the reference assembler is the check.
    """
    from tools.assembler.assembler import AssemblerError, _split_operands

    if backend == "m68k":
        from tools.assembler.m68k import encode
    else:
        from tools.assembler.z80 import encode
    try:
        rebuilt = encode(record.mnemonic, _split_operands(record.operands), {},
                         record.address)
    except (AssemblerError, ValueError, KeyError):
        return False
    return rebuilt == record.raw_bytes


def _data_unit(data: bytes, offset: int, address: int, backend: str) -> DecodedInstruction | None:
    width = 2 if backend == "m68k" else 1
    raw = data[offset:offset + width]
    if len(raw) < width:
        return None
    if backend == "m68k":
        mnemonic, operand = "DC.W", f"${int.from_bytes(raw, 'big'):04X}"
        line = f"{address:08X}: {raw.hex().upper()}  DC.W {operand}"
    else:
        mnemonic, operand = "db", f"{raw[0]:02X}h" if raw[0] < 0xA0 else f"0{raw[0]:02X}h"
        line = f"{address & 0xFFFF:08X}: {raw.hex().upper()}  db {operand}"
    return make_record(address, raw, mnemonic, operand, line, backend,
                       flags=("undecodable",))


def _decode_one(
    data: bytes, offset: int, address: int, backend: str, strict: bool = False
) -> tuple[DecodedInstruction, int] | None:
    """Decode exactly one instruction from data[offset:].

    Returns the record and the next byte offset, or None when the remaining
    bytes cannot form a complete instruction. The caller owns address
    arithmetic, because each backend has its own address-space width.
    """
    chunk = data[offset:]
    if not chunk:
        return None
    records: list[DecodedInstruction] = []

    def _collect(record: DecodedInstruction) -> None:
        records.append(record)

    def _sink(_line: str) -> None:
        pass

    stream = io.BytesIO(chunk)
    if backend == "m68k":
        d.disassemble(address, 1, d._make_word_reader(stream), _sink, record_cb=_collect)
    else:
        d.disassemble_z80(address, 1, d._make_byte_reader(stream), _sink, record_cb=_collect)

    if not records:
        return None
    record = records[0]
    if record.length <= 0 or record.length > len(chunk):
        return None
    if strict and ("undecodable" in record.flags or not _canonical(record, backend)):
        data_record = _data_unit(data, offset, address, backend)
        if data_record is None:
            return None
        return data_record, offset + data_record.length
    return record, offset + record.length


def decode(
    data: bytes,
    *,
    address: int = 0,
    cpu: str = DEFAULT_CPU,
    count: int = 1000,
    stop_on_flow: bool | None = None,
    include_trailing: bool = True,
    strict: bool = False,
) -> DecodeResult:
    """Decode up to `count` instructions from the start of `data`.

    `address` is the logical address of the first byte; the Z80 backend prints
    it masked to its 16-bit address space, and the logical address wraps there
    too. `count` counts instructions on both backends. When `stop_on_flow` is
    None the backend policy applies: Z80 stops on a terminating opcode, 68000
    does not stop. Set `include_trailing` to False when the input was only a
    read window and the remaining bytes are not part of the requested range.
    With `strict`, bytes that do not form a valid, canonical instruction are
    emitted as one data unit (`DC.W` word on the 68000, `db` byte on the Z80)
    flagged `undecodable`.
    """
    backend = select_backend(cpu)
    if count < 1:
        raise DisassemblerError("count must be positive")
    if address < 0:
        raise DisassemblerError("address must be non-negative")
    if stop_on_flow is None:
        stop_on_flow = backend == "z80"

    address_mask = 0xFFFF if backend == "z80" else 0xFFFFFFFF
    records: list[DecodedInstruction] = []
    offset = 0
    current = address & address_mask
    for _ in range(count):
        one = _decode_one(data, offset, current, backend, strict)
        if one is None:
            break
        record, offset = one
        records.append(record)
        current = (current + record.length) & address_mask
        if stop_on_flow and record.stop:
            break

    trailing = bytes(data[offset:]) if include_trailing else b""
    return DecodeResult(
        records=tuple(records),
        backend=backend,
        start_address=address & address_mask,
        coverage=offset,
        trailing=trailing,
        trailing_address=current,
    )


def decode_range(
    data: bytes,
    start: int,
    end: int,
    *,
    cpu: str = DEFAULT_CPU,
    count: int | None = None,
    stop_on_flow: bool | None = None,
    include_trailing: bool = True,
    strict: bool = False,
) -> DecodeResult:
    """Decode the half-open file range [start, end) against its own address."""
    if start < 0 or end < start or end > len(data):
        raise DisassemblerError("invalid range")
    if count is not None and count < 1:
        raise DisassemblerError("count must be positive")
    return decode(
        data[start:end],
        address=start,
        cpu=cpu,
        count=count if count is not None else max(1, end - start),
        stop_on_flow=stop_on_flow,
        include_trailing=include_trailing,
        strict=strict,
    )

