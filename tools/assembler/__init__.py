"""Byte-perfect 68000 assembler used as a reference implementation."""
from tools.common import first_difference

from .assembler import (
    AssemblerError,
    AssemblyResult,
    ListingEntry,
    assemble,
    evaluate,
)

__all__ = [
    "AssemblerError",
    "AssemblyResult",
    "ListingEntry",
    "assemble",
    "evaluate",
    "first_difference",
]
