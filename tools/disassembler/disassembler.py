"""disassembler.py - Desassemblador 68000 e Z80 portado de clown68000/clownz80.

O caminho 68000 mantém o port completo de `clown68000` (opcode.c /
disassembler.c). O caminho Z80 porta `ClownZ80_DecodeInstructionMetadata` e o
formatador de `tools/clownz80/source/{common.c,disassembler.c}`.

Backend de `api.py`; a linha de comando é `python -m tools.disassembler.cli decode`.
"""

from __future__ import annotations

import struct
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import IntEnum, auto
from typing import BinaryIO

try:  # funciona tanto como modulo de pacote quanto como script solto
    from .records import DecodedInstruction, make_record
except ImportError:  # pragma: no cover - caminho de script direto
    from records import DecodedInstruction, make_record


# ---------------------------------------------------------------------------
# Auxiliares de extensão de sinal e formatação hexadecimal
# ---------------------------------------------------------------------------
def cc_sign_extend_uint(bits: int, value: int) -> int:
    """Estende o sinal de um inteiro sem sinal de `bits` bits para `int`."""
    sign_bit = 1 << (bits - 1)
    if value & sign_bit:
        return value - (1 << bits)
    return value


def format_signed_hex(value: int, bits: int) -> str:
    """Formata um inteiro com sinal em hexadecimal no estilo 68000 (`$10` / `-$10`)."""
    signed = cc_sign_extend_uint(bits, value)
    width = bits // 4
    if signed < 0:
        return f"-${-signed:0{width}X}"
    return f"${signed:0{width}X}"


# ---------------------------------------------------------------------------
# Enumerações (espelhando instruction.h e opcode.h)
# ---------------------------------------------------------------------------
class Instruction(IntEnum):
    ABCD = 0
    ADD = 1
    ADDA = 2
    ADDAQ = 3
    ADDI = 4
    ADDQ = 5
    ADDX = 6
    AND = 7
    ANDI = 8
    ANDI_TO_CCR = 9
    ANDI_TO_SR = 10
    ASD_MEMORY = 11
    ASD_REGISTER = 12
    BCC_SHORT = 13
    BCC_WORD = 14
    BCHG_DYNAMIC = 15
    BCHG_STATIC = 16
    BCLR_DYNAMIC = 17
    BCLR_STATIC = 18
    BRA_SHORT = 19
    BRA_WORD = 20
    BSET_DYNAMIC = 21
    BSET_STATIC = 22
    BSR_SHORT = 23
    BSR_WORD = 24
    BTST_DYNAMIC = 25
    BTST_STATIC = 26
    CHK = 27
    CLR = 28
    CMP = 29
    CMPA = 30
    CMPI = 31
    CMPM = 32
    DBCC = 33
    DIVS = 34
    DIVU = 35
    EOR = 36
    EORI = 37
    EORI_TO_CCR = 38
    EORI_TO_SR = 39
    EXG = 40
    EXT = 41
    ILLEGAL = 42
    JMP = 43
    JSR = 44
    LEA = 45
    LINK = 46
    LSD_MEMORY = 47
    LSD_REGISTER = 48
    MOVE = 49
    MOVE_FROM_SR = 50
    MOVE_TO_CCR = 51
    MOVE_TO_SR = 52
    MOVE_USP = 53
    MOVEA = 54
    MOVEM = 55
    MOVEP = 56
    MOVEQ = 57
    MULS = 58
    MULU = 59
    NBCD = 60
    NEG = 61
    NEGX = 62
    NOP = 63
    NOT = 64
    OR = 65
    ORI = 66
    ORI_TO_CCR = 67
    ORI_TO_SR = 68
    PEA = 69
    RESET = 70
    ROD_MEMORY = 71
    ROD_REGISTER = 72
    ROXD_MEMORY = 73
    ROXD_REGISTER = 74
    RTE = 75
    RTR = 76
    RTS = 77
    SBCD = 78
    SCC = 79
    STOP = 80
    SUB = 81
    SUBA = 82
    SUBAQ = 83
    SUBI = 84
    SUBQ = 85
    SUBX = 86
    SWAP = 87
    TAS = 88
    TRAP = 89
    TRAPV = 90
    TST = 91
    UNLK = 92
    UNIMPLEMENTED_1 = 93
    UNIMPLEMENTED_2 = 94


class OperationSize(IntEnum):
    NONE = -1
    SHORT = 0
    BYTE = 1
    WORD = 2
    LONGWORD = 3

    @property
    def suffix(self) -> str:
        return {
            OperationSize.SHORT: ".S",
            OperationSize.BYTE: ".B",
            OperationSize.WORD: ".W",
            OperationSize.LONGWORD: ".L",
        }.get(self, "")


class AddressMode(IntEnum):
    DATA_REGISTER = 0
    ADDRESS_REGISTER = 1
    ADDRESS_REGISTER_INDIRECT = 2
    ADDRESS_REGISTER_INDIRECT_POSTINC = 3
    ADDRESS_REGISTER_INDIRECT_PREDEC = 4
    ADDRESS_REGISTER_INDIRECT_DISPLACEMENT = 5
    ADDRESS_REGISTER_INDIRECT_INDEX = 6
    SPECIAL = 7


class OperandAddressMode(IntEnum):
    NONE = -1
    DATA_REGISTER = 0
    ADDRESS_REGISTER = 1
    ADDRESS_REGISTER_INDIRECT = 2
    ADDRESS_REGISTER_INDIRECT_WITH_POSTINCREMENT = 3
    ADDRESS_REGISTER_INDIRECT_WITH_PREDECREMENT = 4
    ADDRESS_REGISTER_INDIRECT_WITH_DISPLACEMENT = 5
    ADDRESS_REGISTER_INDIRECT_WITH_INDEX = 6
    SPECIAL = 7
    STATUS_REGISTER = 8
    CONDITION_CODE_REGISTER = 9
    EMBEDDED_IMMEDIATE = 10
    EMBEDDED_IMMEDIATE_ADDRESS = 11
    USER_STACK_POINTER = 12


class OperandAddressModeSpecial(IntEnum):
    ABSOLUTE_SHORT = 0
    ABSOLUTE_LONG = 1
    PROGRAM_COUNTER_WITH_DISPLACEMENT = 2
    PROGRAM_COUNTER_WITH_INDEX = 3
    IMMEDIATE = 4
    IMMEDIATE_ADDRESS = 5
    REGISTER_LIST = 6
    REGISTER_LIST_REVERSED = 7


# ---------------------------------------------------------------------------
# Estruturas de opcode dividido e operandos descodificados
# ---------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class SplitOpcode:
    """Campos extraídos da palavra de 16 bits do opcode do 68000."""

    raw: int
    high_nibble: int
    bits_6_and_7: int
    bit_8: bool
    primary_register: int
    primary_address_mode: AddressMode
    secondary_address_mode: AddressMode
    secondary_register: int

    @classmethod
    def from_raw(cls, raw: int) -> SplitOpcode:
        return cls(
            raw=raw,
            high_nibble=(raw >> 12) & 0xF,
            bits_6_and_7=(raw >> 6) & 0x3,
            bit_8=(raw & 0x100) != 0,
            primary_register=raw & 0x7,
            primary_address_mode=AddressMode((raw >> 3) & 0x7),
            secondary_address_mode=AddressMode((raw >> 6) & 0x7),
            secondary_register=(raw >> 9) & 0x7,
        )


@dataclass(slots=True)
class Operand:
    """Representa um operando resolvido pelo descodificador (espelha `Operand` em opcode.h)."""

    operation_size: OperationSize = OperationSize.NONE
    address_mode: OperandAddressMode = OperandAddressMode.NONE
    address_mode_register: int = 0
    immediate_value: int = 0


@dataclass(slots=True)
class DecodedOpcode:
    """Resultado completo da descodificação estática de um opcode (espelha `DecodedOpcode`)."""

    instruction: Instruction = Instruction.ILLEGAL
    size: OperationSize = OperationSize.NONE
    operands: tuple[Operand, Operand] = field(default_factory=lambda: (Operand(), Operand()))


# ---------------------------------------------------------------------------
# Descodificação da instrução (espelha GetInstruction em opcode.c)
# ---------------------------------------------------------------------------
_BIT_OPS_DYNAMIC = (
    Instruction.BTST_DYNAMIC,
    Instruction.BCHG_DYNAMIC,
    Instruction.BCLR_DYNAMIC,
    Instruction.BSET_DYNAMIC,
)

_BIT_OPS_STATIC = (
    Instruction.BTST_STATIC,
    Instruction.BCHG_STATIC,
    Instruction.BCLR_STATIC,
    Instruction.BSET_STATIC,
)

_IMMEDIATE_LOGIC_OPS: dict[int, tuple[Instruction, Instruction, Instruction]] = {
    0: (Instruction.ORI_TO_CCR, Instruction.ORI_TO_SR, Instruction.ORI),
    1: (Instruction.ANDI_TO_CCR, Instruction.ANDI_TO_SR, Instruction.ANDI),
    5: (Instruction.EORI_TO_CCR, Instruction.EORI_TO_SR, Instruction.EORI),
}


def _decode_group_0(op: SplitOpcode) -> Instruction:
    if op.bit_8:
        if op.primary_address_mode == AddressMode.ADDRESS_REGISTER:
            return Instruction.MOVEP
        return _BIT_OPS_DYNAMIC[op.bits_6_and_7]

    sr = op.secondary_register
    if sr in _IMMEDIATE_LOGIC_OPS:
        ccr_op, sr_op, std_op = _IMMEDIATE_LOGIC_OPS[sr]
        is_imm = (
            op.primary_address_mode == AddressMode.SPECIAL
            and op.primary_register == OperandAddressModeSpecial.IMMEDIATE
        )
        if is_imm:
            if op.bits_6_and_7 == 0:
                return ccr_op
            if op.bits_6_and_7 == 1:
                return sr_op
            return Instruction.ILLEGAL
        return std_op

    simple_ops = {
        2: Instruction.SUBI,
        3: Instruction.ADDI,
        6: Instruction.CMPI,
    }
    if sr in simple_ops:
        return simple_ops[sr]
    if sr == 4:
        return _BIT_OPS_STATIC[op.bits_6_and_7]
    return Instruction.ILLEGAL


def _decode_group_move(op: SplitOpcode) -> Instruction:
    if (op.raw & 0x01C0) == 0x0040:
        return Instruction.MOVEA
    return Instruction.MOVE


def _decode_group_4(op: SplitOpcode) -> Instruction:
    raw = op.raw
    if op.bit_8:
        if op.bits_6_and_7 == 3:
            return Instruction.LEA
        if op.bits_6_and_7 == 2:
            return Instruction.CHK
        return Instruction.ILLEGAL

    if (raw & 0x0800) == 0:
        if op.bits_6_and_7 == 3:
            return {
                0: Instruction.MOVE_FROM_SR,
                2: Instruction.MOVE_TO_CCR,
                3: Instruction.MOVE_TO_SR,
            }.get(op.secondary_register, Instruction.ILLEGAL)
        return {
            0: Instruction.NEGX,
            1: Instruction.CLR,
            2: Instruction.NEG,
            3: Instruction.NOT,
        }.get(op.secondary_register, Instruction.ILLEGAL)

    if (raw & 0x0200) == 0:
        if (raw & 0x0FB8) == 0x0880:
            return Instruction.EXT
        if (raw & 0x0FC0) == 0x0800:
            return Instruction.NBCD
        if (raw & 0x0FF8) == 0x0840:
            return Instruction.SWAP
        if (raw & 0x0FC0) == 0x0840:
            return Instruction.PEA
        if (raw & 0x0B80) == 0x0880:
            return Instruction.MOVEM
        return Instruction.ILLEGAL

    if raw in (0x4AFA, 0x4AFB, 0x4AFC):
        return Instruction.ILLEGAL
    if (raw & 0x0FC0) == 0x0AC0:
        return Instruction.TAS
    if (raw & 0x0F00) == 0x0A00:
        return Instruction.TST
    if (raw & 0x0FF0) == 0x0E40:
        return Instruction.TRAP
    if (raw & 0x0FF8) == 0x0E50:
        return Instruction.LINK
    if (raw & 0x0FF8) == 0x0E58:
        return Instruction.UNLK
    if (raw & 0x0FF0) == 0x0E60:
        return Instruction.MOVE_USP
    if (raw & 0x0FF8) == 0x0E70:
        return {
            0: Instruction.RESET,
            1: Instruction.NOP,
            2: Instruction.STOP,
            3: Instruction.RTE,
            5: Instruction.RTS,
            6: Instruction.TRAPV,
            7: Instruction.RTR,
        }.get(op.primary_register, Instruction.ILLEGAL)
    if (raw & 0x0FC0) == 0x0E80:
        return Instruction.JSR
    if (raw & 0x0FC0) == 0x0EC0:
        return Instruction.JMP
    return Instruction.ILLEGAL


def _decode_group_5(op: SplitOpcode) -> Instruction:
    is_addr_reg = op.primary_address_mode == AddressMode.ADDRESS_REGISTER
    if op.bits_6_and_7 == 3:
        return Instruction.DBCC if is_addr_reg else Instruction.SCC
    if is_addr_reg:
        return Instruction.SUBAQ if op.bit_8 else Instruction.ADDAQ
    return Instruction.SUBQ if op.bit_8 else Instruction.ADDQ


def _decode_group_6(op: SplitOpcode) -> Instruction:
    is_word = (op.raw & 0x00FF) == 0
    if op.secondary_register != 0:
        return Instruction.BCC_WORD if is_word else Instruction.BCC_SHORT
    if op.bit_8:
        return Instruction.BSR_WORD if is_word else Instruction.BSR_SHORT
    return Instruction.BRA_WORD if is_word else Instruction.BRA_SHORT


def _decode_group_8(op: SplitOpcode) -> Instruction:
    if op.bits_6_and_7 == 3:
        return Instruction.DIVS if op.bit_8 else Instruction.DIVU
    if (op.raw & 0x0170) == 0x0100:
        return Instruction.SBCD
    return Instruction.OR


def _decode_group_9(op: SplitOpcode) -> Instruction:
    if op.bits_6_and_7 == 3:
        return Instruction.SUBA
    if (op.raw & 0x0130) == 0x0100:
        return Instruction.SUBX
    return Instruction.SUB


def _decode_group_b(op: SplitOpcode) -> Instruction:
    if op.bits_6_and_7 == 3:
        return Instruction.CMPA
    if not op.bit_8:
        return Instruction.CMP
    if op.primary_address_mode == AddressMode.ADDRESS_REGISTER:
        return Instruction.CMPM
    return Instruction.EOR


def _decode_group_c(op: SplitOpcode) -> Instruction:
    if op.bits_6_and_7 == 3:
        return Instruction.MULS if op.bit_8 else Instruction.MULU
    if (op.raw & 0x0130) == 0x0100:
        return Instruction.ABCD if op.bits_6_and_7 == 0 else Instruction.EXG
    return Instruction.AND


def _decode_group_d(op: SplitOpcode) -> Instruction:
    if op.bits_6_and_7 == 3:
        return Instruction.ADDA
    if (op.raw & 0x0130) == 0x0100:
        return Instruction.ADDX
    return Instruction.ADD


def _decode_group_e(op: SplitOpcode) -> Instruction:
    if op.bits_6_and_7 == 3:
        if op.secondary_register > 3:
            # 0xE8C0-0xEFFF: bit-field instructions (68020+), illegal on the 68000.
            return Instruction.ILLEGAL
        return (
            Instruction.ASD_MEMORY,
            Instruction.LSD_MEMORY,
            Instruction.ROXD_MEMORY,
            Instruction.ROD_MEMORY,
        )[op.secondary_register]
    return {
        0x0000: Instruction.ASD_REGISTER,
        0x0008: Instruction.LSD_REGISTER,
        0x0010: Instruction.ROXD_REGISTER,
        0x0018: Instruction.ROD_REGISTER,
    }[op.raw & 0x0018]


_GROUP_DECODERS: dict[int, Callable[[SplitOpcode], Instruction]] = {
    0x0: _decode_group_0,
    0x1: _decode_group_move,
    0x2: _decode_group_move,
    0x3: _decode_group_move,
    0x4: _decode_group_4,
    0x5: _decode_group_5,
    0x6: _decode_group_6,
    0x7: lambda _: Instruction.MOVEQ,
    0x8: _decode_group_8,
    0x9: _decode_group_9,
    0xA: lambda _: Instruction.UNIMPLEMENTED_1,
    0xB: _decode_group_b,
    0xC: _decode_group_c,
    0xD: _decode_group_d,
    0xE: _decode_group_e,
    0xF: lambda _: Instruction.UNIMPLEMENTED_2,
}


def get_instruction(opcode: SplitOpcode) -> Instruction:
    """Descodifica a instrução correspondente a um `SplitOpcode`."""
    decoder = _GROUP_DECODERS.get(opcode.high_nibble)
    return decoder(opcode) if decoder is not None else Instruction.ILLEGAL


def decode_opcode(raw: int) -> Instruction:
    """Descodifica uma palavra de 16 bits numa `Instruction`."""
    return get_instruction(SplitOpcode.from_raw(raw))


# ---------------------------------------------------------------------------
# Resolução de tamanho e operandos (espelha GetSize / DecodeOpcodeAndOperands)
# ---------------------------------------------------------------------------
_SIZE_FROM_BITS_6_7: tuple[OperationSize, OperationSize, OperationSize, OperationSize] = (
    OperationSize.BYTE,
    OperationSize.WORD,
    OperationSize.LONGWORD,
    OperationSize.NONE,
)

_STANDARD_ALU_SIZE_INSTRUCTIONS = frozenset({
    Instruction.ADD,
    Instruction.ADDI,
    Instruction.ADDQ,
    Instruction.ADDAQ,
    Instruction.ADDX,
    Instruction.AND,
    Instruction.ANDI,
    Instruction.ASD_REGISTER,
    Instruction.CMP,
    Instruction.CMPI,
    Instruction.CMPM,
    Instruction.CLR,
    Instruction.EOR,
    Instruction.EORI,
    Instruction.LSD_REGISTER,
    Instruction.NEG,
    Instruction.NEGX,
    Instruction.NOT,
    Instruction.OR,
    Instruction.ORI,
    Instruction.ROD_REGISTER,
    Instruction.ROXD_REGISTER,
    Instruction.SUB,
    Instruction.SUBI,
    Instruction.SUBQ,
    Instruction.SUBAQ,
    Instruction.SUBX,
    Instruction.TST,
})


def get_size(instruction: Instruction, opcode: SplitOpcode) -> OperationSize:
    """Determina o `OperationSize` de uma instrução (espelha `GetSize` em opcode.c)."""
    if instruction in _STANDARD_ALU_SIZE_INSTRUCTIONS:
        return _SIZE_FROM_BITS_6_7[opcode.bits_6_and_7]

    if instruction in (Instruction.MOVE, Instruction.MOVEA):
        move_size = (opcode.raw >> 12) & 0x3
        if move_size == 1:
            return OperationSize.BYTE
        if move_size == 3:
            return OperationSize.WORD
        if move_size == 2:
            return OperationSize.LONGWORD
        return OperationSize.NONE

    if instruction in (Instruction.ADDA, Instruction.CMPA, Instruction.SUBA):
        return OperationSize.LONGWORD if opcode.bit_8 else OperationSize.WORD

    if instruction == Instruction.EXT:
        return OperationSize.LONGWORD if (opcode.raw & 0x0040) else OperationSize.WORD

    if instruction in (Instruction.BRA_SHORT, Instruction.BSR_SHORT, Instruction.BCC_SHORT):
        return OperationSize.SHORT

    if instruction in (
        Instruction.BRA_WORD,
        Instruction.BSR_WORD,
        Instruction.BCC_WORD,
        Instruction.ASD_MEMORY,
        Instruction.LSD_MEMORY,
        Instruction.ROD_MEMORY,
        Instruction.ROXD_MEMORY,
        Instruction.CHK,
        Instruction.DIVS,
        Instruction.DIVU,
        Instruction.MULS,
        Instruction.MULU,
        Instruction.MOVE_FROM_SR,
        Instruction.MOVE_TO_CCR,
        Instruction.MOVE_TO_SR,
        Instruction.ANDI_TO_SR,
        Instruction.EORI_TO_SR,
        Instruction.ORI_TO_SR,
        Instruction.UNIMPLEMENTED_1,
        Instruction.UNIMPLEMENTED_2,
    ):
        return OperationSize.WORD

    if instruction in (
        Instruction.ABCD,
        Instruction.SBCD,
        Instruction.NBCD,
        Instruction.SCC,
        Instruction.TAS,
        Instruction.ANDI_TO_CCR,
        Instruction.EORI_TO_CCR,
        Instruction.ORI_TO_CCR,
    ):
        return OperationSize.BYTE

    if instruction in (
        Instruction.BCHG_DYNAMIC,
        Instruction.BCHG_STATIC,
        Instruction.BCLR_DYNAMIC,
        Instruction.BCLR_STATIC,
        Instruction.BSET_DYNAMIC,
        Instruction.BSET_STATIC,
        Instruction.BTST_DYNAMIC,
        Instruction.BTST_STATIC,
    ):
        if opcode.primary_address_mode == AddressMode.DATA_REGISTER:
            return OperationSize.LONGWORD
        return OperationSize.BYTE

    if instruction in (Instruction.EXG, Instruction.MOVEQ, Instruction.MOVE_USP):
        return OperationSize.LONGWORD

    if instruction in (Instruction.MOVEM, Instruction.MOVEP):
        return OperationSize.LONGWORD if (opcode.raw & 0x0040) else OperationSize.WORD

    return OperationSize.NONE


def _ea_operand(mode: AddressMode, reg: int, size: OperationSize) -> Operand:
    """Constrói um `Operand` a partir de um modo de endereçamento efetivo de 6 bits."""
    return Operand(
        operation_size=size,
        address_mode=OperandAddressMode(int(mode)),
        address_mode_register=reg,
    )


def _special_operand(special: OperandAddressModeSpecial, size: OperationSize = OperationSize.NONE) -> Operand:
    return Operand(
        operation_size=size,
        address_mode=OperandAddressMode.SPECIAL,
        address_mode_register=int(special),
    )


def _immediate_operand(value: int, size: OperationSize = OperationSize.NONE) -> Operand:
    return Operand(
        operation_size=size,
        address_mode=OperandAddressMode.EMBEDDED_IMMEDIATE,
        immediate_value=value,
    )


def decode_opcode_and_operands(raw: int) -> DecodedOpcode:
    """Descodifica uma palavra de 16 bits numa estrutura `DecodedOpcode` completa."""
    op = SplitOpcode.from_raw(raw)
    instr = get_instruction(op)
    size = get_size(instr, op)
    src = Operand()
    dst = Operand()

    primary_ea = _ea_operand(op.primary_address_mode, op.primary_register, size)

    # 1. Instruções sem operandos
    if instr in (
        Instruction.ILLEGAL,
        Instruction.NOP,
        Instruction.RESET,
        Instruction.RTE,
        Instruction.RTR,
        Instruction.RTS,
        Instruction.TRAPV,
    ):
        pass

    # 2. Operando único em EA primário
    elif instr in (
        Instruction.ASD_MEMORY,
        Instruction.LSD_MEMORY,
        Instruction.ROD_MEMORY,
        Instruction.ROXD_MEMORY,
        Instruction.CLR,
        Instruction.JMP,
        Instruction.JSR,
        Instruction.NBCD,
        Instruction.NEG,
        Instruction.NEGX,
        Instruction.NOT,
        Instruction.PEA,
        Instruction.SCC,
        Instruction.TAS,
        Instruction.TST,
    ):
        src = primary_ea

    # 3. Operando único em registo
    elif instr in (Instruction.EXT, Instruction.SWAP):
        src = Operand(size, OperandAddressMode.DATA_REGISTER, op.primary_register)
    elif instr == Instruction.UNLK:
        src = Operand(size, OperandAddressMode.ADDRESS_REGISTER, op.primary_register)
    elif instr == Instruction.TRAP:
        src = _immediate_operand(raw & 0x000F)
    elif instr == Instruction.STOP:
        src = _special_operand(OperandAddressModeSpecial.IMMEDIATE, OperationSize.WORD)
    elif instr in (Instruction.UNIMPLEMENTED_1, Instruction.UNIMPLEMENTED_2):
        src = _immediate_operand(raw, OperationSize.WORD)

    # 4. Saltos relativos (curtos e de 16 bits) e DBcc
    elif instr in (Instruction.BRA_SHORT, Instruction.BSR_SHORT, Instruction.BCC_SHORT):
        src = Operand(
            operation_size=OperationSize.SHORT,
            address_mode=OperandAddressMode.EMBEDDED_IMMEDIATE_ADDRESS,
            immediate_value=cc_sign_extend_uint(8, raw & 0x00FF),
        )
    elif instr in (Instruction.BRA_WORD, Instruction.BSR_WORD, Instruction.BCC_WORD):
        src = _special_operand(OperandAddressModeSpecial.IMMEDIATE_ADDRESS, OperationSize.WORD)
    elif instr == Instruction.DBCC:
        src = Operand(OperationSize.WORD, OperandAddressMode.DATA_REGISTER, op.primary_register)
        dst = _special_operand(OperandAddressModeSpecial.IMMEDIATE_ADDRESS, OperationSize.WORD)

    # 5. LINK
    elif instr == Instruction.LINK:
        src = Operand(OperationSize.LONGWORD, OperandAddressMode.ADDRESS_REGISTER, op.primary_register)
        dst = _special_operand(OperandAddressModeSpecial.IMMEDIATE, OperationSize.WORD)

    # 6. MOVE / MOVEA / variantes SR, CCR, USP / MOVEQ
    elif instr == Instruction.MOVE:
        src = primary_ea
        dst = _ea_operand(op.secondary_address_mode, op.secondary_register, size)
    elif instr == Instruction.MOVEA:
        src = primary_ea
        dst = Operand(size, OperandAddressMode.ADDRESS_REGISTER, op.secondary_register)
    elif instr == Instruction.MOVE_FROM_SR:
        src = Operand(OperationSize.WORD, OperandAddressMode.STATUS_REGISTER)
        dst = primary_ea
    elif instr == Instruction.MOVE_TO_CCR:
        src = primary_ea
        dst = Operand(OperationSize.WORD, OperandAddressMode.CONDITION_CODE_REGISTER)
    elif instr == Instruction.MOVE_TO_SR:
        src = primary_ea
        dst = Operand(OperationSize.WORD, OperandAddressMode.STATUS_REGISTER)
    elif instr == Instruction.MOVE_USP:
        an = Operand(OperationSize.LONGWORD, OperandAddressMode.ADDRESS_REGISTER, op.primary_register)
        usp = Operand(OperationSize.LONGWORD, OperandAddressMode.USER_STACK_POINTER)
        if raw & 0x0008:
            src, dst = usp, an
        else:
            src, dst = an, usp
    elif instr == Instruction.MOVEQ:
        src = _immediate_operand(raw & 0x00FF, OperationSize.BYTE)
        dst = Operand(OperationSize.LONGWORD, OperandAddressMode.DATA_REGISTER, op.secondary_register)

    # 7. MOVEM e MOVEP
    elif instr == Instruction.MOVEM:
        if raw & 0x0400:  # Memória -> Registos
            src = primary_ea
            dst = _special_operand(OperandAddressModeSpecial.REGISTER_LIST, size)
        else:  # Registos -> Memória
            list_mode = (
                OperandAddressModeSpecial.REGISTER_LIST_REVERSED
                if op.primary_address_mode == AddressMode.ADDRESS_REGISTER_INDIRECT_PREDEC
                else OperandAddressModeSpecial.REGISTER_LIST
            )
            src = _special_operand(list_mode, size)
            dst = primary_ea
    elif instr == Instruction.MOVEP:
        disp_ea = Operand(
            size,
            OperandAddressMode.ADDRESS_REGISTER_INDIRECT_WITH_DISPLACEMENT,
            op.primary_register,
        )
        dn = Operand(size, OperandAddressMode.DATA_REGISTER, op.secondary_register)
        if raw & 0x0080:
            src, dst = dn, disp_ea
        else:
            src, dst = disp_ea, dn

    # 8. Operações imediatas (ADDI, SUBI, CMPI, ANDI, EORI, ORI + CCR/SR)
    elif instr in (
        Instruction.ADDI,
        Instruction.SUBI,
        Instruction.CMPI,
        Instruction.ANDI,
        Instruction.EORI,
        Instruction.ORI,
    ):
        src = _special_operand(OperandAddressModeSpecial.IMMEDIATE, size)
        dst = primary_ea
    elif instr in (Instruction.ANDI_TO_CCR, Instruction.EORI_TO_CCR, Instruction.ORI_TO_CCR):
        src = _special_operand(OperandAddressModeSpecial.IMMEDIATE, OperationSize.BYTE)
        dst = Operand(OperationSize.BYTE, OperandAddressMode.CONDITION_CODE_REGISTER)
    elif instr in (Instruction.ANDI_TO_SR, Instruction.EORI_TO_SR, Instruction.ORI_TO_SR):
        src = _special_operand(OperandAddressModeSpecial.IMMEDIATE, OperationSize.WORD)
        dst = Operand(OperationSize.WORD, OperandAddressMode.STATUS_REGISTER)

    # 9. ADDQ / SUBQ / ADDAQ / SUBAQ
    elif instr in (Instruction.ADDQ, Instruction.SUBQ):
        src = _immediate_operand(op.secondary_register or 8, size)
        dst = primary_ea
    elif instr in (Instruction.ADDAQ, Instruction.SUBAQ):
        src = _immediate_operand(op.secondary_register or 8, size)
        dst = Operand(size, OperandAddressMode.ADDRESS_REGISTER, op.primary_register)

    # 10. Manipulação de bits (dinâmica e estática)
    elif instr in (
        Instruction.BCHG_DYNAMIC,
        Instruction.BCLR_DYNAMIC,
        Instruction.BSET_DYNAMIC,
        Instruction.BTST_DYNAMIC,
    ):
        src = Operand(OperationSize.LONGWORD, OperandAddressMode.DATA_REGISTER, op.secondary_register)
        dst = primary_ea
    elif instr in (
        Instruction.BCHG_STATIC,
        Instruction.BCLR_STATIC,
        Instruction.BSET_STATIC,
        Instruction.BTST_STATIC,
    ):
        src = _special_operand(OperandAddressModeSpecial.IMMEDIATE, OperationSize.BYTE)
        dst = primary_ea

    # 11. Deslocamentos e rotações em registo
    elif instr in (
        Instruction.ASD_REGISTER,
        Instruction.LSD_REGISTER,
        Instruction.ROD_REGISTER,
        Instruction.ROXD_REGISTER,
    ):
        if raw & 0x0020:
            src = Operand(OperationSize.BYTE, OperandAddressMode.DATA_REGISTER, op.secondary_register)
        else:
            src = _immediate_operand(op.secondary_register or 8, OperationSize.BYTE)
        dst = Operand(size, OperandAddressMode.DATA_REGISTER, op.primary_register)

    # 12. ALU direcional (ADD, AND, OR, SUB) e EOR
    elif instr in (Instruction.ADD, Instruction.AND, Instruction.OR, Instruction.SUB):
        dn = Operand(size, OperandAddressMode.DATA_REGISTER, op.secondary_register)
        if op.bit_8:
            src, dst = dn, primary_ea
        else:
            src, dst = primary_ea, dn
    elif instr == Instruction.EOR:
        src = Operand(size, OperandAddressMode.DATA_REGISTER, op.secondary_register)
        dst = primary_ea

    # 13. ALU com destino fixo em Dn ou An (CHK, CMP, DIVS, DIVU, MULS, MULU, ADDA, CMPA, SUBA, LEA)
    elif instr in (
        Instruction.CHK,
        Instruction.CMP,
        Instruction.DIVS,
        Instruction.DIVU,
        Instruction.MULS,
        Instruction.MULU,
    ):
        src = primary_ea
        dst = Operand(size, OperandAddressMode.DATA_REGISTER, op.secondary_register)
    elif instr in (Instruction.ADDA, Instruction.CMPA, Instruction.SUBA, Instruction.LEA):
        src = primary_ea
        dst = Operand(size, OperandAddressMode.ADDRESS_REGISTER, op.secondary_register)

    # 14. Operações entre pares de registos (ABCD, SBCD, ADDX, SUBX, CMPM, EXG)
    elif instr in (Instruction.ABCD, Instruction.SBCD, Instruction.ADDX, Instruction.SUBX):
        if raw & 0x0008:
            src = Operand(size, OperandAddressMode.ADDRESS_REGISTER_INDIRECT_WITH_PREDECREMENT, op.primary_register)
            dst = Operand(size, OperandAddressMode.ADDRESS_REGISTER_INDIRECT_WITH_PREDECREMENT, op.secondary_register)
        else:
            src = Operand(size, OperandAddressMode.DATA_REGISTER, op.primary_register)
            dst = Operand(size, OperandAddressMode.DATA_REGISTER, op.secondary_register)
    elif instr == Instruction.CMPM:
        src = Operand(size, OperandAddressMode.ADDRESS_REGISTER_INDIRECT_WITH_POSTINCREMENT, op.primary_register)
        dst = Operand(size, OperandAddressMode.ADDRESS_REGISTER_INDIRECT_WITH_POSTINCREMENT, op.secondary_register)
    elif instr == Instruction.EXG:
        opmode = (raw >> 3) & 0x1F
        if opmode == 0x08:  # Dx, Dy
            src = Operand(size, OperandAddressMode.DATA_REGISTER, op.secondary_register)
            dst = Operand(size, OperandAddressMode.DATA_REGISTER, op.primary_register)
        elif opmode == 0x09:  # Ax, Ay
            src = Operand(size, OperandAddressMode.ADDRESS_REGISTER, op.secondary_register)
            dst = Operand(size, OperandAddressMode.ADDRESS_REGISTER, op.primary_register)
        elif opmode == 0x11:  # Dx, Ay
            src = Operand(size, OperandAddressMode.DATA_REGISTER, op.secondary_register)
            dst = Operand(size, OperandAddressMode.ADDRESS_REGISTER, op.primary_register)

    return DecodedOpcode(instruction=instr, size=size, operands=(src, dst))


# ---------------------------------------------------------------------------
# Formatação de nomes de instruções, condições e listas de registos
# ---------------------------------------------------------------------------
_CONDITION_NAMES = (
    "T", "F", "HI", "LS", "CC", "CS", "NE", "EQ",
    "VC", "VS", "PL", "MI", "GE", "LT", "GT", "LE",
)


def get_opcode_condition_name(condition: int) -> str:
    """Devolve o sufixo da condição de 4 bits (espelha `GetOpcodeConditionName`)."""
    if 0 <= condition < len(_CONDITION_NAMES):
        return _CONDITION_NAMES[condition]
    return f"{condition:02X}"


def get_instruction_name(instruction: Instruction, raw: int) -> str:
    """Devolve a mnemónica da instrução (espelha `GetInstructionName` em disassembler.c)."""
    op = SplitOpcode.from_raw(raw)
    direction = "L" if op.bit_8 else "R"
    condition = (raw >> 8) & 0xF

    if instruction in (Instruction.BCC_SHORT, Instruction.BCC_WORD):
        return f"B{get_opcode_condition_name(condition)}"
    if instruction == Instruction.DBCC:
        return f"DB{get_opcode_condition_name(condition)}"
    if instruction == Instruction.SCC:
        return f"S{get_opcode_condition_name(condition)}"

    if instruction in (Instruction.ASD_MEMORY, Instruction.ASD_REGISTER):
        return f"AS{direction}"
    if instruction in (Instruction.LSD_MEMORY, Instruction.LSD_REGISTER):
        return f"LS{direction}"
    if instruction in (Instruction.ROD_MEMORY, Instruction.ROD_REGISTER):
        return f"RO{direction}"
    if instruction in (Instruction.ROXD_MEMORY, Instruction.ROXD_REGISTER):
        return f"ROX{direction}"

    overrides = {
        Instruction.ADDAQ: "ADDQ",
        Instruction.SUBAQ: "SUBQ",
        Instruction.BRA_SHORT: "BRA",
        Instruction.BRA_WORD: "BRA",
        Instruction.BSR_SHORT: "BSR",
        Instruction.BSR_WORD: "BSR",
        Instruction.BCHG_DYNAMIC: "BCHG",
        Instruction.BCHG_STATIC: "BCHG",
        Instruction.BCLR_DYNAMIC: "BCLR",
        Instruction.BCLR_STATIC: "BCLR",
        Instruction.BSET_DYNAMIC: "BSET",
        Instruction.BSET_STATIC: "BSET",
        Instruction.BTST_DYNAMIC: "BTST",
        Instruction.BTST_STATIC: "BTST",
        Instruction.MOVE_FROM_SR: "MOVE",
        Instruction.MOVE_TO_CCR: "MOVE",
        Instruction.MOVE_TO_SR: "MOVE",
        Instruction.MOVE_USP: "MOVE",
        Instruction.ANDI_TO_CCR: "ANDI",
        Instruction.ANDI_TO_SR: "ANDI",
        Instruction.EORI_TO_CCR: "EORI",
        Instruction.EORI_TO_SR: "EORI",
        Instruction.ORI_TO_CCR: "ORI",
        Instruction.ORI_TO_SR: "ORI",
        Instruction.UNIMPLEMENTED_1: "DC",
        Instruction.UNIMPLEMENTED_2: "DC",
    }
    return overrides.get(instruction, instruction.name)


_REGISTERS_NORMAL = (
    "D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7",
    "A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7",
)

_REGISTERS_REVERSED = tuple(reversed(_REGISTERS_NORMAL))


def _format_register_list(mask: int, *, reversed_order: bool = False) -> str:
    """Formata uma máscara de 16 bits do `MOVEM` como intervalos (`D0-D3/A0-A6`)."""
    selected = [i for i in range(16) if (mask & (1 << i))]
    if not selected:
        return "#$0000"

    # Ordena na sequência canónica D0..D7, A0..A7
    canonical_indices = sorted(15 - i if reversed_order else i for i in selected)

    parts: list[str] = []
    start = prev = canonical_indices[0]
    for idx in canonical_indices[1:]:
        # Não agrupa D7 diretamente com A0 numa faixa contínua
        if idx == prev + 1 and idx != 8:
            prev = idx
        else:
            parts.append(
                _REGISTERS_NORMAL[start]
                if start == prev
                else f"{_REGISTERS_NORMAL[start]}-{_REGISTERS_NORMAL[prev]}"
            )
            start = prev = idx

    parts.append(
        _REGISTERS_NORMAL[start]
        if start == prev
        else f"{_REGISTERS_NORMAL[start]}-{_REGISTERS_NORMAL[prev]}"
    )
    return "/".join(parts)


# ---------------------------------------------------------------------------
# Leitura de palavras de extensão e formatação de operandos (disassembler.c)
# ---------------------------------------------------------------------------
class _WordStream:
    """Envolve `read_cb` e rastreia o `PC` atual durante a leitura de palavras."""

    def __init__(self, pc: int, read_cb: Callable[[], int | None]) -> None:
        self.pc = pc
        self._read_cb = read_cb

    def read_word(self) -> int:
        word = self._read_cb()
        if word is None:
            raise EOFError("Fim inesperado do fluxo binário ao ler palavra de extensão.")
        self.pc = (self.pc + 2) & 0xFFFFFFFF
        return word & 0xFFFF

    def read_long(self) -> int:
        high = self.read_word()
        low = self.read_word()
        return (high << 16) | low


def _format_index_extension(ext_word: int) -> tuple[int, str]:
    """Descodifica a palavra de extensão breve `(d8, Xn.W/L)` do 68000."""
    reg_type = "A" if (ext_word & 0x8000) else "D"
    reg_num = (ext_word >> 12) & 0x7
    reg_size = "L" if (ext_word & 0x0800) else "W"
    disp8 = cc_sign_extend_uint(8, ext_word & 0xFF)
    return disp8, f"{reg_type}{reg_num}.{reg_size}"


def format_operand(operand: Operand, instruction_pc: int, stream: _WordStream) -> str:
    """Lê eventuais palavras de extensão e formata um `Operand` (espelha `GetOperandName`)."""
    mode = operand.address_mode
    reg = operand.address_mode_register

    if mode == OperandAddressMode.NONE:
        return ""
    if mode == OperandAddressMode.DATA_REGISTER:
        return f"D{reg}"
    if mode == OperandAddressMode.ADDRESS_REGISTER:
        return f"A{reg}"
    if mode == OperandAddressMode.ADDRESS_REGISTER_INDIRECT:
        return f"(A{reg})"
    if mode == OperandAddressMode.ADDRESS_REGISTER_INDIRECT_WITH_POSTINCREMENT:
        return f"(A{reg})+"
    if mode == OperandAddressMode.ADDRESS_REGISTER_INDIRECT_WITH_PREDECREMENT:
        return f"-(A{reg})"
    if mode == OperandAddressMode.ADDRESS_REGISTER_INDIRECT_WITH_DISPLACEMENT:
        disp16 = stream.read_word()
        return f"{format_signed_hex(disp16, 16)}(A{reg})"
    if mode == OperandAddressMode.ADDRESS_REGISTER_INDIRECT_WITH_INDEX:
        ext_word = stream.read_word()
        disp8, idx_str = _format_index_extension(ext_word)
        return f"{format_signed_hex(disp8 & 0xFF, 8)}(A{reg},{idx_str})"
    if mode == OperandAddressMode.STATUS_REGISTER:
        return "SR"
    if mode == OperandAddressMode.CONDITION_CODE_REGISTER:
        return "CCR"
    if mode == OperandAddressMode.USER_STACK_POINTER:
        return "USP"
    if mode == OperandAddressMode.EMBEDDED_IMMEDIATE:
        if operand.operation_size == OperationSize.WORD:
            return f"#${operand.immediate_value & 0xFFFF:04X}"
        return f"#${operand.immediate_value & 0xFF:02X}"
    if mode == OperandAddressMode.EMBEDDED_IMMEDIATE_ADDRESS:
        target = (instruction_pc + 2 + operand.immediate_value) & 0xFFFFFFFF
        return f"${target:08X}"

    # OperandAddressMode.SPECIAL
    special = OperandAddressModeSpecial(reg)
    if special == OperandAddressModeSpecial.ABSOLUTE_SHORT:
        addr16 = stream.read_word()
        return f"(${addr16:04X}).W"
    if special == OperandAddressModeSpecial.ABSOLUTE_LONG:
        addr32 = stream.read_long()
        return f"(${addr32:08X}).L"
    if special == OperandAddressModeSpecial.PROGRAM_COUNTER_WITH_DISPLACEMENT:
        ext_pc = stream.pc
        disp16 = cc_sign_extend_uint(16, stream.read_word())
        target = (ext_pc + disp16) & 0xFFFFFFFF
        return f"${target:08X}(PC)"
    if special == OperandAddressModeSpecial.PROGRAM_COUNTER_WITH_INDEX:
        ext_pc = stream.pc
        ext_word = stream.read_word()
        disp8, idx_str = _format_index_extension(ext_word)
        target = (ext_pc + disp8) & 0xFFFFFFFF
        return f"${target:08X}(PC,{idx_str})"
    if special == OperandAddressModeSpecial.IMMEDIATE:
        if operand.operation_size == OperationSize.LONGWORD:
            return f"#${stream.read_long():08X}"
        if operand.operation_size == OperationSize.BYTE:
            return f"#${stream.read_word() & 0xFF:02X}"
        return f"#${stream.read_word():04X}"
    if special == OperandAddressModeSpecial.IMMEDIATE_ADDRESS:
        ext_pc = stream.pc
        disp16 = cc_sign_extend_uint(16, stream.read_word())
        target = (ext_pc + disp16) & 0xFFFFFFFF
        return f"${target:08X}"
    if special == OperandAddressModeSpecial.REGISTER_LIST:
        return _format_register_list(stream.read_word(), reversed_order=False)
    if special == OperandAddressModeSpecial.REGISTER_LIST_REVERSED:
        return _format_register_list(stream.read_word(), reversed_order=True)

    return ""


# ---------------------------------------------------------------------------
# Motor principal de desassemblagem baseado em callbacks
# ---------------------------------------------------------------------------
def disassemble(
    address: int,
    max_instructions: int,
    read_cb: Callable[[], int | None],
    print_cb: Callable[[str], None],
    user_data: object = None,
    record_cb: Callable[[DecodedInstruction], None] | None = None,
) -> None:
    """Implementação Python de `Clown68000_Disassemble`.

    `record_cb`, quando fornecido, recebe um registro estruturado por
    instrução, derivado dos mesmos dados que produzem a linha impressa.
    """
    consumed: list[int] = []

    def _recorded_read() -> int | None:
        value = read_cb()
        if value is not None:
            consumed.append(value & 0xFFFF)
        return value

    stream = _WordStream(address, _recorded_read)

    for _ in range(max_instructions):
        instruction_pc = stream.pc
        start = len(consumed)
        raw = _recorded_read()
        if raw is None:
            break
        raw &= 0xFFFF
        stream.pc = (instruction_pc + 2) & 0xFFFFFFFF

        decoded = decode_opcode_and_operands(raw)
        src_op, dst_op = decoded.operands

        try:
            # Em `MOVEM <ea>, <regs>`, a máscara de registos vem antes das extensões do <ea>
            if (
                decoded.instruction == Instruction.MOVEM
                and dst_op.address_mode == OperandAddressMode.SPECIAL
                and dst_op.address_mode_register == OperandAddressModeSpecial.REGISTER_LIST
            ):
                dst_str = format_operand(dst_op, instruction_pc, stream)
                src_str = format_operand(src_op, instruction_pc, stream)
            else:
                src_str = format_operand(src_op, instruction_pc, stream)
                dst_str = format_operand(dst_op, instruction_pc, stream)
        except EOFError:
            break

        mnemonic = f"{get_instruction_name(decoded.instruction, raw)}{decoded.size.suffix}"
        if src_str and dst_str:
            operand_text = f"{src_str},{dst_str}"
        else:
            operand_text = src_str or dst_str

        if operand_text:
            line = f"{instruction_pc:08X}: {raw:04X}  {mnemonic:<8} {operand_text}"
        else:
            line = f"{instruction_pc:08X}: {raw:04X}  {mnemonic}"

        raw_bytes = b"".join(word.to_bytes(2, "big") for word in consumed[start:])
        record = make_record(
            instruction_pc, raw_bytes, mnemonic, operand_text, line, "m68k"
        )
        print_cb(line)
        if record_cb is not None:
            record_cb(record)


# ---------------------------------------------------------------------------
# Z80: portas de common.c e disassembler.c do clownz80
# ---------------------------------------------------------------------------
class Z80Opcode(IntEnum):
    """Espelha `ClownZ80_Opcode` (common.h)."""

    NOP = 0
    EX_AF_AF = auto()
    DJNZ = auto()
    JR_UNCONDITIONAL = auto()
    JR_CONDITIONAL = auto()
    LD_16BIT = auto()
    ADD_HL = auto()
    LD_8BIT = auto()
    INC_16BIT = auto()
    DEC_16BIT = auto()
    INC_8BIT = auto()
    DEC_8BIT = auto()
    RLCA = auto()
    RRCA = auto()
    RLA = auto()
    RRA = auto()
    DAA = auto()
    CPL = auto()
    SCF = auto()
    CCF = auto()
    HALT = auto()
    ADD_A = auto()
    ADC_A = auto()
    SUB = auto()
    SBC_A = auto()
    AND = auto()
    XOR = auto()
    OR = auto()
    CP = auto()
    RET_CONDITIONAL = auto()
    POP = auto()
    RET_UNCONDITIONAL = auto()
    EXX = auto()
    JP_HL = auto()
    LD_SP_HL = auto()
    JP_CONDITIONAL = auto()
    JP_UNCONDITIONAL = auto()
    CB_PREFIX = auto()
    OUT = auto()
    IN = auto()
    EX_SP_HL = auto()
    EX_DE_HL = auto()
    DI = auto()
    EI = auto()
    CALL_CONDITIONAL = auto()
    PUSH = auto()
    CALL_UNCONDITIONAL = auto()
    DD_PREFIX = auto()
    ED_PREFIX = auto()
    FD_PREFIX = auto()
    RST = auto()
    RLC = auto()
    RRC = auto()
    RL = auto()
    RR = auto()
    SLA = auto()
    SRA = auto()
    SLL = auto()
    SRL = auto()
    BIT = auto()
    RES = auto()
    SET = auto()
    IN_REGISTER = auto()
    IN_NO_REGISTER = auto()
    OUT_REGISTER = auto()
    OUT_NO_REGISTER = auto()
    SBC_HL = auto()
    ADC_HL = auto()
    NEG = auto()
    RETN = auto()
    RETI = auto()
    IM = auto()
    LD_I_A = auto()
    LD_R_A = auto()
    LD_A_I = auto()
    LD_A_R = auto()
    RRD = auto()
    RLD = auto()
    LDI = auto()
    LDD = auto()
    LDIR = auto()
    LDDR = auto()
    CPI = auto()
    CPD = auto()
    CPIR = auto()
    CPDR = auto()
    INI = auto()
    IND = auto()
    INIR = auto()
    INDR = auto()
    OUTI = auto()
    OUTD = auto()
    OTIR = auto()
    OTDR = auto()


class Z80Operand(IntEnum):
    """Espelha `ClownZ80_Operand` (common.h)."""

    NONE = 0
    A = auto()
    B = auto()
    C = auto()
    D = auto()
    E = auto()
    H = auto()
    L = auto()
    IXH = auto()
    IXL = auto()
    IYH = auto()
    IYL = auto()
    AF = auto()
    BC = auto()
    DE = auto()
    HL = auto()
    IX = auto()
    IY = auto()
    PC = auto()
    SP = auto()
    BC_INDIRECT = auto()
    DE_INDIRECT = auto()
    HL_INDIRECT = auto()
    IX_INDIRECT = auto()
    IY_INDIRECT = auto()
    ADDRESS = auto()
    LITERAL_8BIT = auto()
    LITERAL_16BIT = auto()


class Z80Condition(IntEnum):
    """Espelha `ClownZ80_Condition` (common.h)."""

    NOT_ZERO = 0
    ZERO = 1
    NOT_CARRY = 2
    CARRY = 3
    PARITY_OVERFLOW = 4
    PARITY_EQUALITY = 5
    PLUS = 6
    MINUS = 7


class Z80InstructionMode(IntEnum):
    NORMAL = 0
    BITS = 1
    MISC = 2


class Z80RegisterMode(IntEnum):
    HL = 0
    IX = 1
    IY = 2


@dataclass(slots=True)
class Z80InstructionMetadata:
    """Espelha `ClownZ80_InstructionMetadata` (common.h)."""

    opcode: Z80Opcode = Z80Opcode.NOP
    operands: list[Z80Operand] = field(
        default_factory=lambda: [Z80Operand.NONE, Z80Operand.NONE]
    )
    condition: Z80Condition = Z80Condition.NOT_ZERO
    embedded_literal: int = 0
    has_displacement: bool = False


_Z80_REGISTERS = (
    Z80Operand.B,
    Z80Operand.C,
    Z80Operand.D,
    Z80Operand.E,
    Z80Operand.H,
    Z80Operand.L,
    Z80Operand.HL_INDIRECT,
    Z80Operand.A,
)
_Z80_REGISTER_PAIRS_1 = (
    Z80Operand.BC,
    Z80Operand.DE,
    Z80Operand.HL,
    Z80Operand.SP,
)
_Z80_REGISTER_PAIRS_2 = (
    Z80Operand.BC,
    Z80Operand.DE,
    Z80Operand.HL,
    Z80Operand.AF,
)
_Z80_ARITHMETIC_LOGIC_OPCODES = (
    Z80Opcode.ADD_A,
    Z80Opcode.ADC_A,
    Z80Opcode.SUB,
    Z80Opcode.SBC_A,
    Z80Opcode.AND,
    Z80Opcode.XOR,
    Z80Opcode.OR,
    Z80Opcode.CP,
)
_Z80_ROTATE_SHIFT_OPCODES = (
    Z80Opcode.RLC,
    Z80Opcode.RRC,
    Z80Opcode.RL,
    Z80Opcode.RR,
    Z80Opcode.SLA,
    Z80Opcode.SRA,
    Z80Opcode.SLL,
    Z80Opcode.SRL,
)
_Z80_BLOCK_OPCODES = (
    (Z80Opcode.LDI, Z80Opcode.LDD, Z80Opcode.LDIR, Z80Opcode.LDDR),
    (Z80Opcode.CPI, Z80Opcode.CPD, Z80Opcode.CPIR, Z80Opcode.CPDR),
    (Z80Opcode.INI, Z80Opcode.IND, Z80Opcode.INIR, Z80Opcode.INDR),
    (Z80Opcode.OUTI, Z80Opcode.OUTD, Z80Opcode.OTIR, Z80Opcode.OTDR),
)


def decode_z80_instruction_metadata(
    mode: Z80InstructionMode,
    register_mode: Z80RegisterMode,
    opcode_byte: int,
) -> Z80InstructionMetadata:
    """Porta `ClownZ80_DecodeInstructionMetadata` (common.c)."""
    x = (opcode_byte >> 6) & 3
    y = (opcode_byte >> 3) & 7
    z = opcode_byte & 7
    p = (y >> 1) & 3
    q = (y & 1) != 0

    metadata = Z80InstructionMetadata()
    operands = metadata.operands

    if mode is Z80InstructionMode.NORMAL:
        if x == 0:
            if z == 0:
                if y == 0:
                    metadata.opcode = Z80Opcode.NOP
                elif y == 1:
                    metadata.opcode = Z80Opcode.EX_AF_AF
                elif y == 2:
                    metadata.opcode = Z80Opcode.DJNZ
                    operands[0] = Z80Operand.LITERAL_8BIT
                elif y == 3:
                    metadata.opcode = Z80Opcode.JR_UNCONDITIONAL
                    operands[0] = Z80Operand.LITERAL_8BIT
                else:
                    metadata.opcode = Z80Opcode.JR_CONDITIONAL
                    operands[0] = Z80Operand.LITERAL_8BIT
                    metadata.condition = Z80Condition(y - 4)
            elif z == 1:
                if not q:
                    metadata.opcode = Z80Opcode.LD_16BIT
                    operands[0] = Z80Operand.LITERAL_16BIT
                    operands[1] = _Z80_REGISTER_PAIRS_1[p]
                else:
                    metadata.opcode = Z80Opcode.ADD_HL
                    operands[0] = _Z80_REGISTER_PAIRS_1[p]
                    operands[1] = Z80Operand.HL
            elif z == 2:
                indirect = (
                    Z80Operand.BC_INDIRECT,
                    Z80Operand.DE_INDIRECT,
                    Z80Operand.ADDRESS,
                    Z80Operand.ADDRESS,
                )[p]
                accumulator_or_hl = Z80Operand.HL if p == 2 else Z80Operand.A
                metadata.opcode = (
                    Z80Opcode.LD_16BIT if p == 2 else Z80Opcode.LD_8BIT
                )
                operands[0], operands[1] = (
                    (accumulator_or_hl, indirect)
                    if not q
                    else (indirect, accumulator_or_hl)
                )
            elif z == 3:
                metadata.opcode = (
                    Z80Opcode.INC_16BIT if not q else Z80Opcode.DEC_16BIT
                )
                operands[1] = _Z80_REGISTER_PAIRS_1[p]
            elif z == 4:
                metadata.opcode = Z80Opcode.INC_8BIT
                operands[1] = _Z80_REGISTERS[y]
            elif z == 5:
                metadata.opcode = Z80Opcode.DEC_8BIT
                operands[1] = _Z80_REGISTERS[y]
            elif z == 6:
                metadata.opcode = Z80Opcode.LD_8BIT
                operands[0] = Z80Operand.LITERAL_8BIT
                operands[1] = _Z80_REGISTERS[y]
            else:
                metadata.opcode = (
                    Z80Opcode.RLCA,
                    Z80Opcode.RRCA,
                    Z80Opcode.RLA,
                    Z80Opcode.RRA,
                    Z80Opcode.DAA,
                    Z80Opcode.CPL,
                    Z80Opcode.SCF,
                    Z80Opcode.CCF,
                )[y]
        elif x == 1:
            if z == 6 and y == 6:
                metadata.opcode = Z80Opcode.HALT
            else:
                metadata.opcode = Z80Opcode.LD_8BIT
                operands[0] = _Z80_REGISTERS[z]
                operands[1] = _Z80_REGISTERS[y]
        elif x == 2:
            metadata.opcode = _Z80_ARITHMETIC_LOGIC_OPCODES[y]
            operands[0] = _Z80_REGISTERS[z]
        else:
            if z == 0:
                metadata.opcode = Z80Opcode.RET_CONDITIONAL
                metadata.condition = Z80Condition(y)
            elif z == 1:
                if not q:
                    metadata.opcode = Z80Opcode.POP
                    operands[1] = _Z80_REGISTER_PAIRS_2[p]
                elif p == 0:
                    metadata.opcode = Z80Opcode.RET_UNCONDITIONAL
                elif p == 1:
                    metadata.opcode = Z80Opcode.EXX
                elif p == 2:
                    metadata.opcode = Z80Opcode.JP_HL
                    operands[0] = Z80Operand.HL
                else:
                    metadata.opcode = Z80Opcode.LD_SP_HL
                    operands[0] = Z80Operand.HL
            elif z == 2:
                metadata.opcode = Z80Opcode.JP_CONDITIONAL
                metadata.condition = Z80Condition(y)
                operands[0] = Z80Operand.LITERAL_16BIT
            elif z == 3:
                if y == 0:
                    metadata.opcode = Z80Opcode.JP_UNCONDITIONAL
                    operands[0] = Z80Operand.LITERAL_16BIT
                elif y == 1:
                    metadata.opcode = Z80Opcode.CB_PREFIX
                    metadata.has_displacement = register_mode is not Z80RegisterMode.HL
                elif y == 2:
                    metadata.opcode = Z80Opcode.OUT
                    operands[0] = Z80Operand.LITERAL_8BIT
                elif y == 3:
                    metadata.opcode = Z80Opcode.IN
                    operands[0] = Z80Operand.LITERAL_8BIT
                elif y == 4:
                    metadata.opcode = Z80Opcode.EX_SP_HL
                    operands[1] = Z80Operand.HL
                elif y == 5:
                    metadata.opcode = Z80Opcode.EX_DE_HL
                elif y == 6:
                    metadata.opcode = Z80Opcode.DI
                else:
                    metadata.opcode = Z80Opcode.EI
            elif z == 4:
                metadata.opcode = Z80Opcode.CALL_CONDITIONAL
                metadata.condition = Z80Condition(y)
                operands[0] = Z80Operand.LITERAL_16BIT
            elif z == 5:
                if not q:
                    metadata.opcode = Z80Opcode.PUSH
                    operands[0] = _Z80_REGISTER_PAIRS_2[p]
                elif p == 0:
                    metadata.opcode = Z80Opcode.CALL_UNCONDITIONAL
                    operands[0] = Z80Operand.LITERAL_16BIT
                elif p == 1:
                    metadata.opcode = Z80Opcode.DD_PREFIX
                elif p == 2:
                    metadata.opcode = Z80Opcode.ED_PREFIX
                else:
                    metadata.opcode = Z80Opcode.FD_PREFIX
            elif z == 6:
                metadata.opcode = _Z80_ARITHMETIC_LOGIC_OPCODES[y]
                operands[0] = Z80Operand.LITERAL_8BIT
            else:
                metadata.opcode = Z80Opcode.RST
                metadata.embedded_literal = y * 8
    elif mode is Z80InstructionMode.BITS:
        if x == 0:
            metadata.opcode = _Z80_ROTATE_SHIFT_OPCODES[y]
            operands[1] = _Z80_REGISTERS[z]
        elif x == 1:
            metadata.opcode = Z80Opcode.BIT
            operands[1] = _Z80_REGISTERS[z]
            metadata.embedded_literal = 1 << y
        elif x == 2:
            metadata.opcode = Z80Opcode.RES
            operands[1] = _Z80_REGISTERS[z]
            # O C guarda ~(1 << y), mas o próprio BitmaskToIndex espera uma máscara
            # de um bit; usar 1 << y evita o assert e mantém o índice correto.
            metadata.embedded_literal = 1 << y
        else:
            metadata.opcode = Z80Opcode.SET
            operands[1] = _Z80_REGISTERS[z]
            metadata.embedded_literal = 1 << y
    else:
        if x in (0, 3):
            metadata.opcode = Z80Opcode.NOP
        elif x == 1:
            if z == 0:
                metadata.opcode = (
                    Z80Opcode.IN_REGISTER if y != 6 else Z80Opcode.IN_NO_REGISTER
                )
                metadata.embedded_literal = y
            elif z == 1:
                metadata.opcode = (
                    Z80Opcode.OUT_REGISTER if y != 6 else Z80Opcode.OUT_NO_REGISTER
                )
                metadata.embedded_literal = y
            elif z == 2:
                metadata.opcode = (
                    Z80Opcode.SBC_HL if not q else Z80Opcode.ADC_HL
                )
                operands[0] = _Z80_REGISTER_PAIRS_1[p]
                operands[1] = Z80Operand.HL
            elif z == 3:
                metadata.opcode = Z80Opcode.LD_16BIT
                operands[0], operands[1] = (
                    (_Z80_REGISTER_PAIRS_1[p], Z80Operand.ADDRESS)
                    if not q
                    else (Z80Operand.ADDRESS, _Z80_REGISTER_PAIRS_1[p])
                )
            elif z == 4:
                metadata.opcode = Z80Opcode.NEG
            elif z == 5:
                metadata.opcode = Z80Opcode.RETN if y != 1 else Z80Opcode.RETI
            elif z == 6:
                metadata.opcode = Z80Opcode.IM
                metadata.embedded_literal = (0, 0, 1, 2)[y & 3]
            else:
                metadata.opcode = (
                    Z80Opcode.LD_I_A,
                    Z80Opcode.LD_R_A,
                    Z80Opcode.LD_A_I,
                    Z80Opcode.LD_A_R,
                    Z80Opcode.RRD,
                    Z80Opcode.RLD,
                    Z80Opcode.NOP,
                    Z80Opcode.NOP,
                )[y]
        elif z <= 3 and y >= 4:
            metadata.opcode = _Z80_BLOCK_OPCODES[z][y - 4]
        else:
            metadata.opcode = Z80Opcode.NOP

    # Converte HL/H/L para IX/IY quando DD/FD está ativo (common.c, linhas 439-522).
    for index in range(2):
        if operands[index ^ 1] in (
            Z80Operand.HL_INDIRECT,
            Z80Operand.IX_INDIRECT,
            Z80Operand.IY_INDIRECT,
        ):
            continue

        operand = operands[index]
        if operand is Z80Operand.H:
            if register_mode is Z80RegisterMode.IX:
                operands[index] = Z80Operand.IXH
            elif register_mode is Z80RegisterMode.IY:
                operands[index] = Z80Operand.IYH
        elif operand is Z80Operand.L:
            if register_mode is Z80RegisterMode.IX:
                operands[index] = Z80Operand.IXL
            elif register_mode is Z80RegisterMode.IY:
                operands[index] = Z80Operand.IYL
        elif operand is Z80Operand.HL:
            if register_mode is Z80RegisterMode.IX:
                operands[index] = Z80Operand.IX
            elif register_mode is Z80RegisterMode.IY:
                operands[index] = Z80Operand.IY
        elif operand is Z80Operand.HL_INDIRECT:
            if register_mode is Z80RegisterMode.IX:
                operands[index] = Z80Operand.IX_INDIRECT
                metadata.has_displacement = True
            elif register_mode is Z80RegisterMode.IY:
                operands[index] = Z80Operand.IY_INDIRECT
                metadata.has_displacement = True

    return metadata


_Z80_OPCODE_NAMES: dict[Z80Opcode, str] = {
    Z80Opcode.NOP: "nop",
    Z80Opcode.EX_AF_AF: "ex",
    Z80Opcode.DJNZ: "djnz",
    Z80Opcode.JR_UNCONDITIONAL: "jr",
    Z80Opcode.JR_CONDITIONAL: "jr",
    Z80Opcode.LD_16BIT: "ld",
    Z80Opcode.ADD_HL: "add",
    Z80Opcode.LD_8BIT: "ld",
    Z80Opcode.INC_16BIT: "inc",
    Z80Opcode.DEC_16BIT: "dec",
    Z80Opcode.INC_8BIT: "inc",
    Z80Opcode.DEC_8BIT: "dec",
    Z80Opcode.RLCA: "rlca",
    Z80Opcode.RRCA: "rrca",
    Z80Opcode.RLA: "rla",
    Z80Opcode.RRA: "rra",
    Z80Opcode.DAA: "daa",
    Z80Opcode.CPL: "cpl",
    Z80Opcode.SCF: "scf",
    Z80Opcode.CCF: "ccf",
    Z80Opcode.HALT: "halt",
    Z80Opcode.ADD_A: "add",
    Z80Opcode.ADC_A: "adc",
    Z80Opcode.SUB: "sub",
    Z80Opcode.SBC_A: "sbc",
    Z80Opcode.AND: "and",
    Z80Opcode.XOR: "xor",
    Z80Opcode.OR: "or",
    Z80Opcode.CP: "cp",
    Z80Opcode.RET_CONDITIONAL: "ret",
    Z80Opcode.POP: "pop",
    Z80Opcode.RET_UNCONDITIONAL: "ret",
    Z80Opcode.EXX: "exx",
    Z80Opcode.JP_HL: "jp",
    Z80Opcode.LD_SP_HL: "ld",
    Z80Opcode.JP_CONDITIONAL: "jp",
    Z80Opcode.JP_UNCONDITIONAL: "jp",
    Z80Opcode.CB_PREFIX: "[CB PREFIX]",
    Z80Opcode.OUT: "out",
    Z80Opcode.IN: "in",
    Z80Opcode.EX_SP_HL: "ex",
    Z80Opcode.EX_DE_HL: "ex",
    Z80Opcode.DI: "di",
    Z80Opcode.EI: "ei",
    Z80Opcode.CALL_CONDITIONAL: "call",
    Z80Opcode.PUSH: "push",
    Z80Opcode.CALL_UNCONDITIONAL: "call",
    Z80Opcode.DD_PREFIX: "[DD PREFIX]",
    Z80Opcode.ED_PREFIX: "[ED PREFIX]",
    Z80Opcode.FD_PREFIX: "[FD PREFIX]",
    Z80Opcode.RST: "rst",
    Z80Opcode.RLC: "rlc",
    Z80Opcode.RRC: "rrc",
    Z80Opcode.RL: "rl",
    Z80Opcode.RR: "rr",
    Z80Opcode.SLA: "sla",
    Z80Opcode.SRA: "sra",
    Z80Opcode.SLL: "sll",
    Z80Opcode.SRL: "srl",
    Z80Opcode.BIT: "bit",
    Z80Opcode.RES: "res",
    Z80Opcode.SET: "set",
    Z80Opcode.IN_REGISTER: "in",
    Z80Opcode.IN_NO_REGISTER: "in",
    Z80Opcode.OUT_REGISTER: "out",
    Z80Opcode.OUT_NO_REGISTER: "out",
    Z80Opcode.SBC_HL: "sbc",
    Z80Opcode.ADC_HL: "adc",
    Z80Opcode.NEG: "neg",
    Z80Opcode.RETN: "retn",
    Z80Opcode.RETI: "reti",
    Z80Opcode.IM: "im",
    Z80Opcode.LD_I_A: "ld",
    Z80Opcode.LD_R_A: "ld",
    Z80Opcode.LD_A_I: "ld",
    Z80Opcode.LD_A_R: "ld",
    Z80Opcode.RRD: "rrd",
    Z80Opcode.RLD: "rld",
    Z80Opcode.LDI: "ldi",
    Z80Opcode.LDD: "ldd",
    Z80Opcode.LDIR: "ldir",
    Z80Opcode.LDDR: "lddr",
    Z80Opcode.CPI: "cpi",
    Z80Opcode.CPD: "cpd",
    Z80Opcode.CPIR: "cpir",
    Z80Opcode.CPDR: "cpdr",
    Z80Opcode.INI: "ini",
    Z80Opcode.IND: "ind",
    Z80Opcode.INIR: "inir",
    Z80Opcode.INDR: "indr",
    Z80Opcode.OUTI: "outi",
    Z80Opcode.OUTD: "outd",
    Z80Opcode.OTIR: "otir",
    Z80Opcode.OTDR: "otdr",
}

_Z80_CONDITION_NAMES = {
    Z80Condition.NOT_ZERO: "nz",
    Z80Condition.ZERO: "z",
    Z80Condition.NOT_CARRY: "nc",
    Z80Condition.CARRY: "c",
    Z80Condition.PARITY_OVERFLOW: "po",
    Z80Condition.PARITY_EQUALITY: "pe",
    Z80Condition.PLUS: "p",
    Z80Condition.MINUS: "m",
}

_Z80_TERMINATING_OPCODES = frozenset({
    Z80Opcode.JR_UNCONDITIONAL,
    Z80Opcode.RET_UNCONDITIONAL,
    Z80Opcode.JP_HL,
    Z80Opcode.JP_UNCONDITIONAL,
    Z80Opcode.RETN,
    Z80Opcode.RETI,
})

_Z80_SIMPLE_OPERAND_NAMES = {
    Z80Operand.A: "a",
    Z80Operand.B: "b",
    Z80Operand.C: "c",
    Z80Operand.D: "d",
    Z80Operand.E: "e",
    Z80Operand.H: "h",
    Z80Operand.L: "l",
    Z80Operand.IXH: "ixh",
    Z80Operand.IXL: "ixl",
    Z80Operand.IYH: "iyh",
    Z80Operand.IYL: "iyl",
    Z80Operand.AF: "af",
    Z80Operand.BC: "bc",
    Z80Operand.DE: "de",
    Z80Operand.HL: "hl",
    Z80Operand.IX: "ix",
    Z80Operand.IY: "iy",
    Z80Operand.PC: "pc",
    Z80Operand.SP: "sp",
    Z80Operand.BC_INDIRECT: "(bc)",
    Z80Operand.DE_INDIRECT: "(de)",
    Z80Operand.HL_INDIRECT: "(hl)",
}


class _Z80ByteStream:
    """Rastreia o próximo endereço Z80 e os bytes crus da instrução atual."""

    def __init__(self, address: int, read_cb: Callable[[], int | None]) -> None:
        self.address = address & 0xFFFF
        self.bytes: list[int] = []
        self.pending_displacement: int | None = None
        self._read_cb = read_cb

    def read_byte(self) -> int:
        value = self._read_cb()
        if value is None:
            raise EOFError("Fim inesperado do fluxo binário ao ler byte Z80.")
        value &= 0xFF
        self.bytes.append(value)
        self.address = (self.address + 1) & 0xFFFF
        return value

    def read_signed_byte(self) -> int:
        return cc_sign_extend_uint(8, self.read_byte())

    def read_two_bytes(self) -> int:
        low = self.read_byte()
        high = self.read_byte()
        return low | (high << 8)


def _z80_hex(value: int) -> str:
    """Formata como o PrintHexadecimal do clownz80 (`0Ah`, `1234h`, `8`)."""
    text = f"{value:X}"
    if text[0] > "9":
        text = f"0{text}"
    if value > 9:
        text += "h"
    return text


def _z80_bit_index(mask: int) -> int:
    """Inverte o BitmaskToIndex do clownz80 para uma máscara de um bit."""
    return mask.bit_length() - 1


def _format_z80_operand(operand: Z80Operand, stream: _Z80ByteStream) -> str:
    simple = _Z80_SIMPLE_OPERAND_NAMES.get(operand)
    if simple is not None:
        return simple

    if operand is Z80Operand.IX_INDIRECT or operand is Z80Operand.IY_INDIRECT:
        if stream.pending_displacement is None:
            offset = stream.read_signed_byte()
        else:
            offset = stream.pending_displacement
            stream.pending_displacement = None
        register = "ix" if operand is Z80Operand.IX_INDIRECT else "iy"
        return f"({register}{offset:+d})"
    if operand is Z80Operand.ADDRESS:
        return f"({_z80_hex(stream.read_two_bytes())})"
    if operand is Z80Operand.LITERAL_8BIT:
        return _z80_hex(stream.read_byte())
    if operand is Z80Operand.LITERAL_16BIT:
        return _z80_hex(stream.read_two_bytes())
    return ""


# `in r,(c)` / `out (c),r` register by the y field; y = 6 is the flags-only
# `in f,(c)` and the undocumented `out (c),0`.
_Z80_IO_REGISTERS = ("b", "c", "d", "e", "h", "l", "f", "a")


def _format_z80_operands(
    metadata: Z80InstructionMetadata, stream: _Z80ByteStream
) -> str:
    """Porta PrintSpecialOperands + PrintOperand (disassembler.c), com operandos trocados."""
    opcode = metadata.opcode
    operands = list(metadata.operands)
    parts: list[str] = []

    if opcode is Z80Opcode.EX_AF_AF:
        parts.append("af,af'")
    elif opcode is Z80Opcode.RET_CONDITIONAL:
        parts.append(_Z80_CONDITION_NAMES[metadata.condition])
    elif opcode is Z80Opcode.JR_CONDITIONAL:
        parts.append(f"{_Z80_CONDITION_NAMES[metadata.condition]},")
        offset = stream.read_signed_byte()
        # O C soma `state.address + ReadSignedByte(state)`; a ordem é indefinida,
        # então usar o endereço após a leitura dá o alvo correto (PC + 2 + d).
        parts.append(_z80_hex((stream.address + offset) & 0xFFFF))
        operands[0] = operands[1] = Z80Operand.NONE
    elif opcode in (Z80Opcode.JR_UNCONDITIONAL, Z80Opcode.DJNZ):
        offset = stream.read_signed_byte()
        parts.append(_z80_hex((stream.address + offset) & 0xFFFF))
        operands[0] = operands[1] = Z80Operand.NONE
    elif opcode in (Z80Opcode.JP_CONDITIONAL, Z80Opcode.CALL_CONDITIONAL):
        parts.append(f"{_Z80_CONDITION_NAMES[metadata.condition]},")
    elif opcode in (Z80Opcode.IN_REGISTER, Z80Opcode.IN_NO_REGISTER):
        parts.append(f"{_Z80_IO_REGISTERS[metadata.embedded_literal]},(c)")
    elif opcode in (Z80Opcode.OUT_REGISTER, Z80Opcode.OUT_NO_REGISTER):
        register = _Z80_IO_REGISTERS[metadata.embedded_literal]
        parts.append(f"(c),{'0' if register == 'f' else register}")
    elif opcode is Z80Opcode.OUT:
        parts.append(f"({_z80_hex(stream.read_byte())}),a")
        operands[0] = operands[1] = Z80Operand.NONE
    elif opcode is Z80Opcode.IN:
        parts.append(f"a,({_z80_hex(stream.read_byte())})")
        operands[0] = operands[1] = Z80Operand.NONE
    elif opcode is Z80Opcode.EX_SP_HL:
        parts.append("(sp),")
    elif opcode is Z80Opcode.EX_DE_HL:
        parts.append("de,hl")
    elif opcode in (Z80Opcode.RST, Z80Opcode.IM):
        parts.append(_z80_hex(metadata.embedded_literal))
    elif opcode in (Z80Opcode.BIT, Z80Opcode.RES, Z80Opcode.SET):
        parts.append(f"{_z80_bit_index(metadata.embedded_literal)},")
    elif opcode in (
        Z80Opcode.LD_I_A,
        Z80Opcode.LD_R_A,
        Z80Opcode.LD_A_I,
        Z80Opcode.LD_A_R,
    ):
        parts.append(
            {
                Z80Opcode.LD_I_A: "i,a",
                Z80Opcode.LD_R_A: "r,a",
                Z80Opcode.LD_A_I: "a,i",
                Z80Opcode.LD_A_R: "a,r",
            }[opcode]
        )
    elif opcode in (Z80Opcode.ADD_A, Z80Opcode.ADC_A, Z80Opcode.SBC_A):
        parts.append("a,")
    elif opcode is Z80Opcode.LD_SP_HL:
        parts.append("sp,")

    if operands[0] is not Z80Operand.NONE and operands[1] is not Z80Operand.NONE:
        parts.append(_format_z80_operand(operands[1], stream))
        parts.append(",")
        parts.append(_format_z80_operand(operands[0], stream))
    elif operands[0] is not Z80Operand.NONE:
        parts.append(_format_z80_operand(operands[0], stream))
    elif operands[1] is not Z80Operand.NONE:
        parts.append(_format_z80_operand(operands[1], stream))

    return "".join(parts)


def disassemble_z80(
    address: int,
    max_instructions: int,
    read_cb: Callable[[], int | None],
    print_cb: Callable[[str], None],
    user_data: object = None,
    record_cb: Callable[[DecodedInstruction], None] | None = None,
) -> None:
    """Porta `ClownZ80_Disassemble` com coluna de bytes crus igual à do 68000.

    `record_cb` recebe um registro por instrução, com os bytes crus exatos e o
    indicador de parada usado pelo driver de varredura.
    """
    stream = _Z80ByteStream(address, read_cb)

    for _ in range(max_instructions):
        instruction_pc = stream.address
        raw_start = len(stream.bytes)
        mode = Z80InstructionMode.NORMAL
        register_mode = Z80RegisterMode.HL
        double_prefix = False
        index_copy = False

        try:
            while True:
                # ED e o segundo byte de DD/FD+CB são descodificados com HL.
                decode_register_mode = (
                    Z80RegisterMode.HL
                    if double_prefix or mode is Z80InstructionMode.MISC
                    else register_mode
                )
                opcode_byte = stream.read_byte()
                metadata = decode_z80_instruction_metadata(
                    mode, decode_register_mode, opcode_byte
                )

                if double_prefix and mode is Z80InstructionMode.BITS:
                    index_copy = metadata.operands[1] is not Z80Operand.HL_INDIRECT
                    if metadata.operands[1] is Z80Operand.HL_INDIRECT:
                        metadata = decode_z80_instruction_metadata(
                            mode, register_mode, opcode_byte
                        )
                    double_prefix = False

                if metadata.opcode is Z80Opcode.CB_PREFIX:
                    if register_mode is not Z80RegisterMode.HL:
                        stream.pending_displacement = stream.read_signed_byte()
                        double_prefix = True
                    mode = Z80InstructionMode.BITS
                    continue
                if metadata.opcode is Z80Opcode.DD_PREFIX:
                    register_mode = Z80RegisterMode.IX
                    continue
                if metadata.opcode is Z80Opcode.ED_PREFIX:
                    mode = Z80InstructionMode.MISC
                    continue
                if metadata.opcode is Z80Opcode.FD_PREFIX:
                    register_mode = Z80RegisterMode.IY
                    continue
                break

            operand_text = _format_z80_operands(metadata, stream)
            if index_copy and stream.pending_displacement is not None:
                # Undocumented DD/FD CB d op: the operation works on (ix+d) /
                # (iy+d); rotates, RES and SET also copy the result to the
                # named register, BIT only tests memory.
                index = "ix" if register_mode is Z80RegisterMode.IX else "iy"
                memory = f"({index}{stream.pending_displacement:+d})"
                stream.pending_displacement = None
                if metadata.opcode is Z80Opcode.BIT:
                    operand_text = operand_text.split(",")[0] + "," + memory
                elif "," in operand_text:
                    bit, register = operand_text.split(",", 1)
                    operand_text = f"{bit},{memory},{register}"
                else:
                    operand_text = f"{memory},{operand_text}"
        except EOFError:
            break

        mnemonic = _Z80_OPCODE_NAMES.get(metadata.opcode, "[INVALID]")
        raw_list = stream.bytes[raw_start:]
        raw_text = " ".join(f"{byte:02X}" for byte in raw_list)
        if operand_text:
            line = f"{instruction_pc:08X}: {raw_text:<11}  {mnemonic:<5} {operand_text}"
        else:
            line = f"{instruction_pc:08X}: {raw_text:<11}  {mnemonic}"

        stop = metadata.opcode in _Z80_TERMINATING_OPCODES
        record = make_record(
            instruction_pc,
            bytes(raw_list),
            mnemonic,
            operand_text,
            line,
            "z80",
            stop=stop,
        )
        print_cb(line)
        if record_cb is not None:
            record_cb(record)

        if stop:
            break


# ---------------------------------------------------------------------------
# Leitores de palavra e byte
# ---------------------------------------------------------------------------
def _make_word_reader(stream: BinaryIO) -> Callable[[], int | None]:
    def _read_word() -> int | None:
        data = stream.read(2)
        if len(data) < 2:
            return None
        return struct.unpack(">H", data)[0]

    return _read_word


def _make_byte_reader(stream: BinaryIO) -> Callable[[], int | None]:
    def _read_byte() -> int | None:
        data = stream.read(1)
        return data[0] if data else None

    return _read_byte
