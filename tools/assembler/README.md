# Assembler toolkit

A small, byte-perfect 68000 and Z80 assembler. It is a reference implementation of the
rules documented in `docs/assembler`: two passes, no optimisation, no implicit
padding, exact lengths, range checks, deterministic output.

It is not a drop-in replacement for a production assembler (no sections, no
object files), but it encodes the whole 68000 and Z80 instruction sets. Its
purpose is to be verifiable: every instruction family has golden byte tests,
and the output is checked against the disassembler in `tools/disassembler`
both ways (assemble, decode, reassemble).

| Module | Role |
|---|---|
| `assembler.py` | Source parsing, expressions, directives, the two passes |
| `m68k.py` | 68000 encoder: every instruction from its effective addresses |
| `z80.py` | Z80 backend: parser, encoder, two passes |
| `preprocessor.py` | Macros, `rept`, conditionals, includes (both CPUs) |

## Design

| Rule | Implementation |
|---|---|
| Sizes before values | An instruction's length depends on its written form only; pass one encodes it with unknown symbols as zero and keeps the length, so forward references resolve without relaxation |
| No `eval` | A small recursive-descent integer expression parser with explicit tokens and symbol lookup |
| No optimisation | `bra.s` stays short, `bra.w` stays word-sized; an out-of-range target is an error |
| No padding | `org` only changes the location counter; an unfilled gap is a hard error |
| No truncation | Every immediate, displacement and data value is range-checked at the point of use |
| Deterministic | Integer arithmetic only, fixed-width fields, sorted symbol output |
| Complete state | The result carries the image, symbol map, listing and origin; nothing is global |

## Syntax

```
label:  mnemonic  operands    ; comment
```

Labels end with a colon; `name equ EXPR` and `name = EXPR` need none.
Semicolons start comments. Numbers accept `$` or `0x` for hex, `%` for binary,
decimal, and character literals of 1 to 4 characters packed big-endian
(`'A'`, `'SEGA'`; `''` inside a literal is a quote). `*` is the current address.
Expressions support `+ - * / << >> & | ^ ~`, parentheses and precedence; `/`
truncates toward zero and division by zero is an error. The Z80 backend also
accepts `1Fh`, `101b` and a lone `$` for the current address.

Sources are read as UTF-8, or as Latin-1 when they are not valid UTF-8
(listings exported with code page comments). Lines end only at `\n` (or
`\r\n`): control characters such as `\x1c`-`\x1e` or `\x85` inside a comment
never split a line. Errors name the source line (`line N: ...`).

### Directives

| Directive | Effect |
|---|---|
| `org EXPR` | Set the location counter; emits no padding |
| `LABEL: equ EXPR`, `LABEL equ EXPR`, `LABEL = EXPR` | Define an immutable symbol |
| `dc.b / dc.w / dc.l` | Byte, word or longword data; strings allowed in `dc.b` |
| `ds.b / ds.w / ds.l COUNT[,FILL]` | Reserve bytes with an explicit fill |
| `dcb.b / dcb.w / dcb.l COUNT,VALUE` | COUNT copies of VALUE (the value is required) |
| `align N[,FILL]` | Pad to the next multiple of N with FILL (default: the `--fill` byte) |
| `even [FILL]` | Emit exactly one pad byte when the counter is odd |
| `incbin START,LENGTH` | Copy raw bytes from the supplied `--rom` image |
| `incbin "NAME"[,OFFSET[,LENGTH]]` | Copy the bytes, or a slice of them, that the caller supplied under NAME (the `files` mapping of `assemble`; the CLI supplies none, so this form is for callers such as the project build) |
| `end` | Stop parsing |
| `name macro P1,P2` ... `endm` | Macro; parameters `\1`..`\9`, `\P1`, `{1}`, `\0` (call size suffix), `\@` (unique per expansion), `narg`; `.local` labels are made unique |
| `rept N` ... `endr` | Repeat block (nests, may contain macro calls) |
| `if EXPR` / `elseif EXPR` / `else` / `endif`, `ifdef`, `ifndef` | Conditionals; comparisons, `&& || !`, `defined(name)`, and symbols defined earlier with `equ`/`=` |
| `.loadtable "FILE"[,ENCODING]`, `.table` | Load a character table (`hexbytes=text` lines, `/hexbytes` for the terminator), relative to the file that names it; default encoding UTF-8 |
| `.string "TEXT",VALUE,...`, `.str` | Text through the loaded table, then its terminator; values are bytes. `\"` is a quote. The longest entry wins |
| `.stringn "TEXT",VALUE,...`, `.strn` | The same without the terminator |
| `include "FILE"` | Include a file, relative to the including file |

Z80 data directives: `db`/`defb`/`dm`, `dw`/`defw` (little endian),
`ds`/`defs COUNT[,FILL]`, `incbin START,LENGTH`.

### 68000 instructions

Every 68000 instruction and addressing mode: `Dn`, `An`, `(An)`, `(An)+`,
`-(An)`, `d16(An)` / `(d16,An)`, `d8(An,Xn.W/L)`, `(addr).W`, `(addr).L`,
`d16(PC)`, `d8(PC,Xn)`, `#imm`, plus `SR`, `CCR`, `USP` and register lists for
`movem`. Each instruction checks its allowed address modes and sizes, so an
illegal combination is an error, never a guessed encoding. PC-relative
operands are written as the target address (`label(pc)`).

No optimisation: `bra` without a size is the word form, an absolute address
without `.w` is the long form, and `add #1,d0` is encoded as `add`, not `addq`
or `addi`. Aliases apply only where the written form has no encoding of its
own: `add/sub/cmp` to `An` become `adda/suba/cmpa`, an immediate source to a
non-`Dn` destination uses the immediate form, `cmp (Ay)+,(Ax)+` is `cmpm`, and
`and/or/eor` to `ccr`/`sr` are `andi/ori/eori`. Unsized instructions default to
`.w`. `moveq` takes `-128..255` or the long a sign-extended byte produces
(`#$FFFFFFE1`). Condition codes: `t f hi ls cc hs cs lo ne eq vc vs pl mi ge lt gt le`,
and `dbra` for `dbf`.

### Z80 instructions

The documented Z80 set with labels and expressions in every operand, plus the
undocumented forms sound drivers use: `ixh ixl iyh iyl`, `sll`/`sl1`,
`in f,(c)`, `out (c),0`, and the `DD/FD CB` register-copy forms
(`rlc (ix+d),b`, `res 0,(iy+d),c`).

## CLI

```
python -m tools.assembler.cli [options] SOURCE   (use --cpu z80 for Z80)
```

| Option | Meaning |
|---|---|
| `-o, --output FILE` | Write the image (otherwise print hex to stdout) |
| `--origin N` | Initial location counter |
| `--rom FILE` | Image supplying `incbin` bytes |
| `--fill N` | Explicit fill byte for `ds` and `even` (default `0xFF`) |
| `--list` | Print the listing to stderr |
| `--symbols` | Print the sorted symbol map to stderr |
| `--cpu {m68k,z80}` | Select the target CPU (default m68k) |
| `--json` | Emit a structured report with SHA-1, size, symbols and image |
| `--verify SHA1` | Build gate: exit non-zero unless the image hash matches |

Examples:

```
python -m tools.assembler.cli source.asm -o built.bin --list --symbols
python -m tools.assembler.cli source.asm --rom original.bin --verify <sha1>
```

The `--verify` gate is the point of the tool: it either reproduces the expected
image exactly or fails, and a deliberate one-byte source change is proven to
break it.

## Python API

```
from tools.assembler import assemble, evaluate, first_difference, AssemblerError

result = assemble(source, rom=rom_bytes, origin=0, fill=0xFF)
result.image        # bytes
result.symbols      # name -> address
result.listing      # per-statement records
result.lines()      # human listing
result.hex()        # uppercase hex
```

`evaluate(expression, symbols, pc)` exposes the integer evaluator.
`first_difference(left, right)` (from `tools.common`) reports the offset of the
first differing byte between two images.

## Round trip with the disassembler

The tests assemble programs, decode the bytes with
`tools/disassembler.api.decode`, reassemble the decoded text and require the
same bytes. Every Z80 opcode sequence is checked this way, and each 68000
golden encoding decodes and reassembles to itself. Run over all 65536 68000
opcode words, every encoding the 68000 accepts round-trips; the words that do
not are reserved address modes and other encodings the CPU rejects (the
disassembler's `strict` mode uses exactly this check). Real game code traced
from Alien Soldier, Alisia Dragoon, After Burner II and Aero the Acro-Bat 2
reassembles byte for byte.

## Known limits

- `ds` counts and `incbin` lengths must be constant at pass one.
- `incbin "NAME"` takes its bytes only from `assemble(..., files={NAME: bytes})`;
  it never reads the disk, and a NAME missing from the mapping is an error.
- No sections, no object output, no relocation.
- 68000 only: no 68010+ instructions or addressing modes.
- Encodings the CPU ignores bits of (a byte immediate with a non-zero high
  byte, a brief extension word with bits 10-8 set) cannot be written; a
  matching build needs `dc.w` there.
- Conditions in the preprocessor see only symbols defined by `equ`/`=` before
  them, not labels; `set` (redefinable symbols) is not supported.
- Addressing modes are never normalised: `move.w #imm,(addr).L` stays absolute
  long, and a short branch stays short.

## Tests

```
python -m unittest discover -s tools/assembler -p "test_*.py" -v
```

`test_assembler.py` (directives, expressions, refusals, determinism, the
negative test), `test_m68k.py` (every 68000 family and addressing mode,
illegal forms refused, assemble-decode-reassemble), `test_z80.py` (golden
bytes, labels, number spellings, every canonical opcode round trip) and
`test_preprocessor.py` (parameters, nesting, conditionals, includes).
