"""Structured decode records shared by the human and machine-readable outputs.

The decoder builds one DecodedInstruction per instruction. The human line and
the structured record are both derived from that single object, so they can
never disagree about an address, a byte, a length, or a mnemonic.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any


@dataclass(frozen=True)
class DecodedInstruction:
    address: int
    raw_bytes: bytes
    length: int
    mnemonic: str
    operands: str
    line: str
    backend: str
    flow: str
    target: int | None
    stop: bool
    flags: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "address": self.address,
            "raw_bytes": [b for b in self.raw_bytes],
            "length": self.length,
            "mnemonic": self.mnemonic,
            "operands": self.operands,
            "target": self.target,
            "flow": self.flow,
            "stop": self.stop,
            "flags": list(self.flags),
            "backend": self.backend,
        }


def format_line(record: DecodedInstruction) -> str:
    """Return the exact human line for a record."""
    return record.line


def to_dict(record: DecodedInstruction) -> dict[str, Any]:
    return record.to_dict()


# Flow classes:
#   sequential          falls through only
#   call                transfers to `target` (when known) and returns
#   return              never falls through (RTS, RET, RETI ...)
#   conditional_return  returns or falls through (Z80 RET cc)
#   unconditional_branch  never falls through; `target` is None when indirect
#   conditional_branch  falls through or goes to `target`
#   exception           never falls through (68000 ILLEGAL)
_M68K_CONDITIONS = {
    "HI", "LS", "CC", "HS", "CS", "LO", "NE", "EQ", "VC", "VS", "PL", "MI",
    "GE", "LT", "GT", "LE",
}
_M68K_DB = {f"DB{c}" for c in _M68K_CONDITIONS | {"T", "F", "RA"}}
_M68K_BCC = {f"B{c}" for c in _M68K_CONDITIONS}


def _m68k_base(mnemonic: str) -> str:
    name = mnemonic.strip().upper()
    return name.split(".")[0].split()[0] if name else ""


def classify_flow(mnemonic: str, backend: str, raw_bytes: bytes = b"") -> str:
    """Classify control flow so a traversal driver can act on it."""
    if backend == "z80":
        return _z80_flow(raw_bytes)[0] if raw_bytes else "sequential"
    base = _m68k_base(mnemonic)
    if base in ("RTS", "RTE", "RTR"):
        return "return"
    if base == "ILLEGAL":
        return "exception"
    if base in ("JSR", "BSR"):
        return "call"
    if base in ("JMP", "BRA"):
        return "unconditional_branch"
    if base in _M68K_BCC or base in _M68K_DB:
        return "conditional_branch"
    return "sequential"


_HEX = r"\$([0-9A-Fa-f]+)"
_M68K_ABSOLUTE = re.compile(r"^\(?" + _HEX + r"\)?\.[WL]$|^" + _HEX + r"\(PC\)$")
_M68K_DIRECT = re.compile(r"^" + _HEX + r"$")


def _m68k_target(base: str, operands: str) -> int | None:
    text = operands.strip().upper()
    if base in _M68K_DB:
        text = text.split(",", 1)[1].strip() if "," in text else ""
        match = _M68K_DIRECT.match(text)
    elif base in ("BRA", "BSR") or base in _M68K_BCC:
        match = _M68K_DIRECT.match(text)
    elif base in ("JMP", "JSR"):
        # Only absolute and PC-relative forms name a fixed target; register
        # indirect and indexed forms are resolved at run time.
        match = _M68K_ABSOLUTE.match(text)
        if match:
            value = match.group(1) or match.group(2)
            number = int(value, 16)
            if text.endswith(".W") and number & 0x8000:
                number |= 0xFFFF0000
            return number & 0xFFFFFFFF
        return None
    else:
        return None
    return int(match.group(1), 16) & 0xFFFFFFFF if match else None


_Z80_JP_CC = {0xC2, 0xCA, 0xD2, 0xDA, 0xE2, 0xEA, 0xF2, 0xFA}
_Z80_CALL_CC = {0xC4, 0xCC, 0xD4, 0xDC, 0xE4, 0xEC, 0xF4, 0xFC}
_Z80_RET_CC = {0xC0, 0xC8, 0xD0, 0xD8, 0xE0, 0xE8, 0xF0, 0xF8}
_Z80_JR = {0x18: "unconditional_branch", 0x20: "conditional_branch",
           0x28: "conditional_branch", 0x30: "conditional_branch",
           0x38: "conditional_branch", 0x10: "conditional_branch"}


def _z80_flow(raw: bytes, address: int = 0) -> tuple[str, int | None]:
    """Flow class and target of one Z80 instruction, from its bytes."""
    op = raw[0]
    if op in (0xDD, 0xFD) and len(raw) >= 2 and raw[1] == 0xE9:
        return "unconditional_branch", None          # jp (ix) / jp (iy)
    if op == 0xED and len(raw) >= 2 and raw[1] in (
            0x45, 0x4D, 0x55, 0x5D, 0x65, 0x6D, 0x75, 0x7D):
        return "return", None                        # retn / reti and mirrors
    if op == 0xC3 and len(raw) >= 3:
        return "unconditional_branch", raw[1] | (raw[2] << 8)
    if op in _Z80_JP_CC and len(raw) >= 3:
        return "conditional_branch", raw[1] | (raw[2] << 8)
    if op in (0xCD,) or op in _Z80_CALL_CC:
        return ("call", raw[1] | (raw[2] << 8)) if len(raw) >= 3 else ("call", None)
    if op in _Z80_JR and len(raw) >= 2:
        disp = raw[1] - 256 if raw[1] > 127 else raw[1]
        return _Z80_JR[op], (address + 2 + disp) & 0xFFFF
    if op == 0xC9:
        return "return", None
    if op in _Z80_RET_CC:
        return "conditional_return", None
    if op == 0xE9:
        return "unconditional_branch", None          # jp (hl)
    if op & 0xC7 == 0xC7:
        return "call", op & 0x38                     # rst n
    return "sequential", None


def extract_target(
    mnemonic: str,
    operands: str,
    backend: str,
    raw_bytes: bytes,
    address: int,
) -> int | None:
    """Resolved control-flow target, or None when it is not fixed.

    68000: branch and DBcc displacements, and JMP/JSR absolute or PC-relative
    operands. Register-indirect and indexed jumps are run-time values and
    return None. Z80: JP, JR, DJNZ, CALL (all conditions) and RST, decoded
    from the instruction bytes.
    """
    if backend == "z80":
        return _z80_flow(raw_bytes, address)[1] if raw_bytes else None
    if not operands:
        return None
    return _m68k_target(_m68k_base(mnemonic), operands)


def make_record(
    address: int,
    raw_bytes: bytes,
    mnemonic: str,
    operands: str,
    line: str,
    backend: str,
    stop: bool = False,
    flags: tuple[str, ...] = (),
) -> DecodedInstruction:
    """Build one record from the values the decoder already computed."""
    if ("[INVALID]" in mnemonic or "[UNDEFINED]" in mnemonic
            or mnemonic.strip().upper().startswith("DC.")):
        flags = (*flags, "undecodable")
    return DecodedInstruction(
        address=address,
        raw_bytes=bytes(raw_bytes),
        length=len(raw_bytes),
        mnemonic=mnemonic,
        operands=operands,
        line=line,
        backend=backend,
        flow=("sequential" if "undecodable" in flags
              else classify_flow(mnemonic, backend, bytes(raw_bytes))),
        target=(None if "undecodable" in flags
                else extract_target(mnemonic, operands, backend, bytes(raw_bytes), address)),
        stop=stop,
        flags=flags,
    )
