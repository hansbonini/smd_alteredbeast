# Project tools

Generic tooling for a split, byte-matching disassembly. A project holds only
data: one `project.yaml` (the pinned ROM identity, the evidence scenarios,
the facts learned by reading the code, the generated segments), the
evidence and the source tree. Verifying, mapping,
assembling and comparing live here.

```
python -m tools.project.cli check PROJECT ROM            identity and every fact
python -m tools.project.cli recon PROJECT ROM            write the map
python -m tools.project.cli recon PROJECT ROM --check    the map is up to date
python -m tools.project.cli build PROJECT ROM            assemble and gate
python -m tools.project.cli build PROJECT ROM --negative also prove the gate fails
python -m tools.project.cli generate PROJECT ROM [--adopt] [--dry-run]
python -m tools.project.cli rename PROJECT ROM OLD NEW   byte-neutral, proven by the build
python -m tools.project.cli compare PROJECT ROM [--reference LISTING]
                            [--dialect ida|plain] [--fixup NAME ...] [--no-fixups]
python -m tools.project.cli inputs PROJECT [--check] [--scenario NAME ...]
python -m tools.project.cli evidence PROJECT ROM [--scenario NAME ...]
python -m tools.project.cli args PROJECT ROM ROUTINE [--register REG ...]
                            [--call-depth N] [--json]
python -m tools.project.cli probe PROJECT ROM [--scenario NAME ...] [--entry ROUTINE ...]
                            [--register REG ...] [--reads] [--read-ignore PC ...]
                            [--verify ROUTINE=CODEC[:SRC:DST][+OPTION=REG] ...]
                            [--dma] [--frames N] [--shown N]
python -m tools.project.cli scan PROJECT ROM [--codec NAME ...] [--decoder ROUTINE=CODEC[:REG] ...]
                            [--min-output N] [--all] [--drafts] [--json]
python -m tools.project.cli shift PROJECT ROM --at START:COUNT [--at ...]
                            [--scenario NAME ...] [--frames N]
```

The cycle is `evidence` -> `check` -> `recon` -> `generate` -> `build`, with
`rename` at any time, `compare` to cross-check against an independent
listing, `args` to find what the code passes to a routine, `probe` to see
it happen in the emulator and `scan` to list candidate streams. `inputs`
needs no ROM.

`PROJECT` is the folder that holds `project.yaml` (or the file itself). `ROM` is the user's own
dump: every command refuses it before reading anything else unless its size
and SHA-1 are the pinned ones (a known unsupported revision is named). Exit
status 0 on success, 1 when a check or the gate fails.

## project.yaml

One file drives the disassembly and the build. The part you write comes
first and is never rewritten by the tools (comments, order and line endings
stay); below a marker line come the sections the tools write:

```yaml
# Notes are welcome anywhere in this part.
format: segacode-project/4
rom:
  title: ...
  revision: REV00
  size: 524288
  sha1: ...
  not_supported: {REV01: ...}
cpu: m68k
evidence: {cdl: evidence/cdl, inputs: evidence/inputs}
scenarios: {pad: megadrive, hold: 4, patterns: {}, runs: []}
build: {main: src/main.asm, output: build/game.bin}
assets: []                      # editable files (see The project tree)
reference: {dialect: ida, fixups: [ida-pc-zero], oracle: build/reference.json,
            report: build/compare.json}
facts: []

# Generated below by tools.project (recon writes the map; generate and rename the units and names). Do not edit.
segments: ...
names: ...
generated: ...
stats: ...
```

Paths are relative to the project folder. The file is read with a strict
schema (`tools.common.yamlfile`): addresses are hex integers with `0x`
(`0x000200`), other integers are plain decimals, `000200` stays a string,
booleans are only `true`/`false`, and a key repeated in one mapping is an
error. A hand-written key below the generated sections is refused. The
generated sections are written in a stable layout (one line per segment or
record), so a change of the map is a readable diff. PyYAML is required.

The generated sections hold only what cannot be derived again
(`tools/project/segments.py`): one segment per map region, in ROM order,
with the units of the source tree inside it:

```yaml
segments:                       # each segment ends where the next one starts
- {start: 0x000000, type: vectors, evidence: 68000 vector table}
- start: 0x000200
  type: code
  evidence: executed in the CDL runs
  units: {0x000200: <sha1>, 0x000208: <sha1>}
- {start: 0x0002A4, type: data, evidence: referenced by 00021A, file: data/palette.asm}
- {start: 0x00044C, type: jumptable, jump: 0x000446, evidence: ...}
- {start: 0x0010F2, type: code, evidence: reached by the static sweep, tier: traced, units: ...}
names: {0x0002A4: Palette}      # names you gave; every other name is derived
generated: {header.asm: <sha1>, macros.asm: <sha1>, main.asm: <sha1>}
stats: {...}                    # what recon counted
detached: {...}                 # units the map no longer fits (only until generate)
```

Derived when the file is read:

- a segment's `end` (the next start; the last one ends with the dump);
- its `name` and `tier` unless they differ from the type's default (names
  `code_`, `data_`, `jtbl_`, `padding_` + address, `Vectors`, `Header`;
  tier `raw` for data, `traced` for jump tables, `confirmed` otherwise);
- the code labels: every key of a code segment's `units` is a routine start
  (`sub`), and the `loc` labels are found again by decoding the code
  segments (branch targets and absolute references to an instruction);
- jump tables and indirect jumps, found again by every `recon` (the counts
  are in `stats`).

## Evidence scenarios

The CDL evidence comes from emulator runs declared in `scenarios`: what to
press and when, with no script. `pad`, `hold`, `patterns` and `region` apply
to every run; each run has a `name`, `frames`, an optional `note`, an optional
`region` (`auto`, `ntsc-u`, `pal`, `ntsc-j`; the console region, written to
the input file) and `inputs`:

```yaml
scenarios:
  pad: megadrive
  hold: 4
  patterns:
    fight:
      step: 24
      rules:
      - roll: 100
        choose:
        - {below: 45, tap: RIGHT, hold: [20, 40]}
      - chance: 3
        inputs:
        - {at: 2, tap: B, hold: 3}
  runs:
  - {name: attract, frames: 12000, inputs: []}
  - {name: attract_jp, frames: 12000, region: ntsc-j, inputs: []}
  - name: play
    frames: 24000
    note: start, then fight
    inputs:
    - {at: 400, tap: START}
    - {at: 760, tap: RIGHT, every: 60, times: 4}
    - {at: 1200, until: 24000, random: fight, seed: 1}
```

The input items (`tap`, `repeat`, `random`), the pattern rules (`roll`/
`choose`, `chance`), the seeded generator and the pads are described in
`tools/emulator/scenarios.py`. A random pattern always expands to the same
events for the same seed.

`inputs` renders every run to `evidence.inputs/<name>.json`
(`segacode-inputs/1`, replayable with `tools.emulator.cli run --inputs`); an
existing file keeps its line endings, and `--check` only reports files that
differ. `evidence` writes the input files, replays each one on the dump and
stores its code/data log as `evidence.cdl/<name>.cdl`, which `recon` reads;
run `recon` afterwards. `--scenario` limits either command to the named runs.

## Facts

A fact is checked against the bytes on every `check`, `recon` and (through
the map) `build`. Nothing in it is trusted.

| Kind | Declares | Proof |
|---|---|---|
| `instruction` (`{"at", "is"}`, inside `code`) | the code that uses a fact | decoded again, text must be identical |
| `stream` | a compressed stream at `start`, `codec`, `class`, `name`, optional `decoded_size` | decoded strictly; length = shortest prefix with the same output |
| `table` | a pointer table and its layout | parsed again; every target stream measured |
| `tree` | a tree of offset tables ending in lists (sprite mappings and the like), `start`, `levels`, `class`, `name` | every node walked again; region = start to the last byte any node reaches; node counts added to the evidence |
| `block` | raw bytes of a known kind, `start` to `end`, `class`, `name`, optional `tier` (e.g. uncompressed tiles sent by DMA) | inside the image, no overlap with any other fact; typed by its evidence |
| `indirect` | the targets of a `JMP (An)` | every load re-decoded; the final instruction chain has no other write to the register in the guarded ranges, no other writer of the saved copy, no other entry into the body |
| `operand` | `at`, `is`, `operands`: the instruction at `at` written with an operand text over labels (`#(DacBank>>16)&$FF,(a1)+`) | `is` decoded again; the line, with the project's names as symbols, assembles to the dump bytes (else `check` and `generate` refuse) |
| `expr` | `region`, `fields` of `{at, type, expr}` (`b`, `w`, `l`, `wle` little-endian word): bytes of a region written as expressions over labels; the rest stays raw | each field inside the region, no overlap, its value equals the dump bytes |
| `align` | `region`, `boundary`, `fill`: `align boundary,fill` before the region (a bank window that must start on a boundary) | the region sits on the boundary in the dump, so the unedited build adds no byte |

With no fact, an immediate moved into an address register (`MOVEA.L #imm,An`)
whose value is a name, or a place inside a mapped region other than the
vectors and the header, is written as that label (`#Map_X,a1`); every other
immediate stays a number unless an `operand` fact names it. The rule can be
wrong: a boot checksum loop starts at `$200` because the header format says
so, not because of the code that sits there; an `operand` fact with the number
(`#$00000200,a0`) keeps it.

These are written over labels too, with nothing to declare: jump tables of
word offsets, of word addresses and of long addresses; `code_fields` (the
label minus the part the code adds, `Routine-$10000`); the fields listed in
`pointers` of a `table` fact; the `dma` fields
(`$9500|((Art_X>>1)&$FF),...`); and the relative offsets of `tree` facts and
`formats` regions that lead to another region
(`(Voices_X+$B)-(Effect_Y)`); the header's ROM end (`RomEnd-1`).

Table layouts:

- `"entries": "offsets"`: word offsets from the table start; the count is the
  first offset / 2 and the first target must follow the offsets.
  `"target": "stream"` (each offset points at a stream),
  `"target": {"count": "dbf.w", "record": ["stream:l", "vram:w"]}` (each
  offset points at a list: a count word holding entries - 1, negative for an
  empty list, as a `DBF` loop reads it, then the records) or
  `"target": {"record": [...]}` without a count (each offset points at one
  record; only the declared fields are parsed and the bytes between records
  stay raw). Lists and records belong to the table region. The target may
  carry `"name"`, the label template of each list or record (`{index}`); the
  default is the table name plus `_{index:02X}`.
- `"entries": {"count": 57, "record": ["cmd:l", "stream:l"]}`: fixed records
  with named fields of size `b`, `w` or `l`, or `dma`: the 3 words a program
  writes to VDP registers 21-23 (`$95xx $96xx $97xx`), read as the DMA source
  address they set (a word with another prefix fails the fact); the generator
  writes them as `dc.w` with the address, and its label, in a comment. A table
  whose records hold no stream pointer leaves `"streams"` out.
- `"streams"` says which fields are stream pointers: `{codec, class, name}`
  for the fields named `stream`, or a mapping `{field: {codec, class, name}}`
  when one record holds several kinds (field names may repeat, e.g.
  `["vdp:l", "kos:l", "vdp:l", "kos:l", "eni:l"]`); `name` is a template
  (`{addr}`); `"skip": N` when the routine handles N bytes at the pointer
  itself (a header it copies) and decodes from pointer + N (the field is
  written `Label-N`). `"invalid": "stale"` keeps a record whose stream fields do not
  all decode as a stale entry (listed in the map) instead of failing; its
  fields that decode are still streams. `"index_base"` numbers entries in the evidence.
  `"ends_at_code"` requires the table to end exactly where that routine
  starts.
- `"formats"` (record layouts only) names the fields that point at structured
  data measured by a format parser (`tools.sound` `FORMATS`, e.g.
  `mucom-68000-song`): `{field: {"format", "class", "name"}}`. Each target
  becomes a region of `class` named `name` (`{addr}`). A target owns the parts
  the parser finds from its start up to the next target or fact start; the
  other parts (a voice table two effects share) must lie inside another fact.
  The generator writes the field as the target's label.
- `"code_fields"` (record layouts only) names the `w`/`l` fields that hold
  the address of code: `{field: {"high": {index: word}}}`. The target is
  (high word << 16) + the field, with the high word of the largest listed
  index at or below the entry's (0 when none: a word loaded into a register
  cleared first). A dispatcher that sets bit 16 for ids from `$90` is
  `{"high": {0x90: 1}}`. Each target seeds the sweep and must start an
  instruction of the final code (recon fails otherwise). With `"invalid":
  "stale"`, an entry whose target is odd, outside the image or inside
  another fact is a stale entry instead of an error. The generator writes
  the field as `dc.w` with the routine label in a comment.

Tree levels: every level but the last is `{"offsets": {...}}` with `count`
`"first-offset"` (the first word / 2), `"min-offset"` (words up to the smallest
offset read so far, for tables whose offsets are not in order),
`"until-negative"` (words up to a negative one, which ends the node) or
`"byte"` (the node's first byte); `direct_from: N` makes the offsets from
index N point one level further down (later entries that skip a level),
`header` (bytes before the words, default 0) and `mask` (offset bits kept,
default `0xFFFF`, e.g. `0x7FFF` when bit 15 flags a mirrored frame); offsets
count from the node start. The last level is `{"list": {"count": "byte+1",
"header": H, "record": R}}`: the first byte holds the records - 1 and a
negative byte is an empty list of that one byte. Or `{"list": {"count":
"flag", "record": R, "flag": F}}`: records of R bytes up to and including the
first whose big-endian value has a bit of F set (a palette list ends at the
word with bit 0 set), or a fixed integer `count` of R-byte records after the
header. A node reached twice is read once. Example (three levels, sprite mappings):

```yaml
levels:
- offsets: {count: first-offset}
- offsets: {count: byte, header: 2, mask: 0x7FFF}
- list: {count: byte+1, header: 5, record: 5}
```

A stream's length needs a strict, bounded codec (see `tools/codecs`, "Stream
length"); a codec without an end marker or size is refused.

## Recon

`recon` seeds a recursive sweep (strict decoding, jump tables) with the
vectors, every executed start in `evidence.cdl/*.cdl` and the indirect
targets; keeps one non-overlapping instruction chain (an executed start
wins); keeps fact regions out of the sweep and types them; cuts the rest into
data regions at every referenced address; names a trailing fill `padding`;
and validates the partition. Classes (segment types) are closed: `vectors`, `header`, `code`,
`jumptable`, `data`, `padding` and the classes the facts declare. Tiers:
`confirmed` (executed, every byte read in a CDL run, or a fact with an explicit
tier), `traced` (static sweep only), `raw` (data not understood).

## Build gate

1. ROM identity.
2. Map validation (closed classes, exact partition).
3. Assembly of `build.main` with the dump available to `incbin`; header
   checksum repaired.
4. Every map region with a `codec` is decoded from the **assembled image** and
   must keep its length and decoded size.
5. Comparison with the dump: the first differing address outside the checksum
   word, both bytes and the owning region.
6. Map, source and symbols agree: every name in use (derived from the map and
   the facts, then your renames and unit names) is assembled at its address,
   every code region starts a code unit, a unit of its own file has the class
   of its region, and no unit crosses a region.

On success the image is written to `build.output`. `--negative` copies the
source folder next to the output, turns the first `nop` of the code units (in
address order) into `rts`, or, when no unit has a `nop`, the first `rts` into
`nop` (both swaps keep the size), and requires the gate to fail inside that
unit.

## Generate

`generate` writes the source tree from the map, the facts and the dump. Who
owns what:

| File | Owner | Rule |
|---|---|---|
| `main.asm`, `macros.asm`, `header.asm` | generator | rendered every run; binary regions as `incbin` of their file in `data/`, jump tables and fact tables typed with labels; an edited copy is refused (`--adopt` replaces one written by an older generator) |
| `68k/<bank>/<name>.asm` | you, once created | one routine each; refreshed only while its text still has the hash the generator recorded (pristine); an edited unit is never touched |
| a non-code segment with a `file` | you | included by `main.asm` in place of the generated data |
| the files of `data/` and of the assets (see The project tree) | generator, then you | written while they still have the recorded hash; once edited they are kept, listed and used by `build` |

Every instruction is decoded in strict mode, printed, assembled alone at its
own address and compared with the dump; one that does not reproduce is
written as raw `dc.w` words with the decoded text as a comment.

When the map no longer fits a unit that is yours (a different end, a new
routine start inside it, a map label it does not define, or a unit the map
no longer has), `generate` writes nothing and lists every collision; a
pristine unit is rendered again or removed instead. Names come from the
symbols first, so renames survive; then from the facts and the map.
`--adopt` also marks units whose text, notice aside, is exactly what the
generator renders as pristine. Files keep their line endings
(`tools.common.write_text`).

Units are stored in their segments. A code unit spans from its key in
`units` to the next key (or the segment end) and is `68k/<bank>/<name>.asm`;
its value is the hash of the text the generator wrote (the pristine check),
`null` while the routine has no unit file yet, or a mapping (`hash`, `file`)
for a unit with another file or no recorded hash. A non-code segment with
`file` (and `hash` when known) is a unit that is yours; every other segment
is rendered inside `main.asm`.

Derived names: `sub_`/`loc_` + address for the code labels, the segment name
for every non-code segment, and the target template of the fact tables.
`names` keeps only the names that differ, a unit's name included (it names
the unit's file). When `recon` changes the map under a unit (its end, its
type, or a start that is no longer a routine), the unit is kept as recorded
in `detached`, with its `end`, `name`, `hash` and `file`, so `generate` can
still render it again or remove it while it is pristine, and report it when
it is yours.

## The project tree

```
data/X.bin                 every binary region, as it is in the ROM
data/X.decompressed.bin    a compressed region that has no asset
<folder>/X.png, .bin, .asm, .mml, .wav   the assets, in the folders project.yaml names
src/main.asm               includes all of them, in ROM order
build/data/                recomputed files of an edited build
```

`X` is the region's current name. `data/` needs no declaration: it holds every
region except code, the header and vectors, jump tables, fill bytes, regions
written from a table fact and data units of yours. The other folders come from
a hand-written top-level `assets` list:

```yaml
assets:
- {class: art, kind: tiles, path: 'gfx/{name}.png'}            # every region of a class
- {region: [Map_X, Map_Y], kind: tilemap, path: 'tilemaps/{name}.bin'}
- {region: Palette_X, kind: palette, path: 'pal/{name}.asm'}
- {class: spritemap, kind: sprites, path: 'spr/{name}.asm'}
- {class: text, kind: text, path: 'text/{name}.asm', options: {table: tbl/latin.tbl}}
- {class: z80, kind: z80, path: 'src/z80/{name}.asm'}
- {class: song, kind: mucom-song, path: 'audio/{name}.mml'}
- {region: Samples, kind: mucom-dac, path: 'audio/{name}_{id}.wav', options: {count: 8, banked: true}}
- {region: Art_Y, kind: tiles, path: 'gfx/{name}.png', options: {width: 8},
   palette: {region: Palette_X, word: 0}}                      # a view, never edited here
```

| Kind | File | Content |
|---|---|---|
| `tiles` | `.png` | 4bpp tiles as an indexed sheet (option `width`, tiles per row, default 16). `palette` names a region and the word where its 16 colours start; it only colours the PNG. The importer reads pixel indices and ignores the PNG's palette |
| `tilemap` | `.bin` | the decompressed bytes: name-table words, block indices |
| `pcm` | `.wav` | raw 8-bit unsigned samples, mono. The option `rate` is required: the samples per second of the player's loop. An edited WAV keeps that rate and the number of samples, both fixed in the player's code |
| `palette` | `.asm` | colour words, 8 per line. With a `tree` fact, every list has a label and the offsets to it are label differences, so a list can grow |
| `sprites` | `.asm` | sprite attributes, from a `tree` fact whose lists have 5-byte records (Y, size, tile word, X): animations and frames with labels, one piece per line. The header length comes from the fact. The piece count of a frame is a plain byte: change it with the pieces. A node that starts inside another one gets its label there. Bytes no offset reaches are marked `not referenced` |
| `text` | `.asm` | texts through a character table (see Texts) |
| `z80` | `.asm` | a Z80 program, stored as it is or compressed (see Z80 programs) |
| `mucom-song`, `mucom-effect` | `.mml` | a MUCOM 68000 song or effect as text (`tools/sound/README.md`, MML) |
| `presmps-songs`, `presmps-effects` | `.mml` | the music in a bank of the pre-SMPS type 1 driver, one file a piece, `{id}` in the path (`tools/sound/README.md`, Pre-SMPS MML). Options: `base` (Z80 address of the region), `tables` (lists of offset, entries, first sound number) and `fixed` (the region keeps its size) |
| `mucom-dac` | `.wav` | one file per sample of a bank, `{id}` in the path (`tools/sound/README.md`, DAC samples) |

- Each entry names exactly one of `region` (a name in use or a list of them:
  renames are followed) or `class` (a default for every region of that class;
  an explicit `region` entry wins, and each class takes one default).
- A region may have one entry for a bank of samples or music (the kinds with
  `{id}` in the path) besides its other one.
- `path` is relative to the project folder, needs a folder of its own (not the
  sources, `data/`, the build or the evidence; a `z80` may be in `src/z80/`), must hold `{name}` and end in
  the kind's extension; two assets never share a path.
- `mucom-dac` takes `count` (entries of the table) and may take `table` (offset
  of the table in the decoded region, default 0), `first` (number of the first
  entry, for the file names), `banked` (played through the Z80 ROM window) and
  `end` (the region keeps its size and the samples must stop there). The region
  keeps its other files: the samples may be part of a program, and its
  `.decompressed.bin` and the WAVs can both be edited, the samples in one of them.
  A WAV is mono, 8- or 16-bit, at the rate of the exported one.
- The kind is a claim about the reader: declare `tiles` only for data the code
  sends to VRAM as tiles.
- Refused: code, jump table, vector and header regions; a region written from a
  table fact; a compressed region as `palette`, `sprites` or `text`; a region holding
  another name in use inside it; an unknown region or class; a second owner.
- Names that differ only in case, or that are Windows device names, are refused:
  their files would collide.

`check` proves every asset reversible on the dump's bytes and prints
`N binary files, M assets round-trip`.

`generate` writes the files and records their hashes in `generated`. A file
whose content is neither what it writes now nor what it recorded is your edit:
kept, listed, never rewritten. A file it never wrote is a collision until
`--adopt`. An untouched file that no region owns any more is removed.

`main.asm` holds `Label: incbin "../data/X.bin"`, with the path of the file to
edit in its comment; a region with expression fields takes slices of its file
between them; palettes, sprite attributes and texts are an `include` under their label.

### Texts

A `text` asset is written with the directives of armips the assembler knows
(`.loadtable`, `.string`, `.stringn`; `tools/assembler/README.md`), through a character table
of the project:

```
01=A
4E38=ぞ
FE={line}
/FF
```

`hexbytes=text`, one entry a line (a space after the `=` is the space character); `/hexbytes` is the terminator `.string` adds
(one zero byte by default). Give control codes a name in braces: a line of the
source ends after them. A byte without an entry is written as `$xx`. The table
is written by hand from the font the text is drawn with; when the font changes, change the table
and the untouched texts are encoded again.

| Option | Meaning |
|---|---|
| `table` | the `.tbl` file, from the project folder (required) |
| `layout` | the steps of one entry, repeated to the end of the region; default `[text]` |
| `ends` | the bytes that end a `text`; default the first byte of the terminator, `[]` when only the next label ends it |
| `stop` | hex bytes that end the list; what follows is raw |
| `row` | each entry on one line, for entries of numbers and sized texts |

| Step | Meaning |
|---|---|
| `b`, `w`, `l` | a number; `vdp:l` names it in the comment |
| `text` | characters up to and including an end byte |
| `text:16` | exactly that many bytes of characters |
| `count` | a word: bytes of the next `text` less one, written as a label difference |
| `size` | two words: columns and rows of the next `text` less one |
| `offsets:5`, `pointers:3` | words from the region's start, or longs, that lead to its texts; read once, before the first entry |
| `bytes`, `bytes:4` | raw bytes |

A text may grow when its layout lets it; a region whose texts all have a fixed
size has to keep its own. A pad byte becomes `even`, so it follows the text. A
word that an edit leaves at an odd address is refused. The number of lines a routine counts
is in its code, not here.

### Z80 programs

A `z80` asset is the disassembled program: the code reached from its first byte,
with labels for every address inside it, and `db` for the rest. `build`
assembles an edited one and, when the region is compressed, encodes it again.
`main.asm` still includes the region's bytes from `data/`.

| Option | Meaning |
|---|---|
| `base` | the Z80 address it is loaded at; default 0 |
| `entries` | addresses of code nothing reaches directly: the interrupt, a return address pushed by hand, dead routines |
| `tables` | `[address, entries]` of tables of routine addresses |
| `pointers` | the same for addresses of data |
| `numbers` | instructions whose word operand falls inside the program but is a length or a step |
| `fixed` | `[address, note]` of what must not move: interrupt vectors, music with absolute addresses, a table whose address the code builds from a byte |

Before something `fixed` there is a `ds` up to its address: it fills what shorter code
leaves, and longer code that does not fit is refused. Prove the list by moving
code and comparing the audio of both images: a missing pointer is
heard, not reported. When a bank kind edits a part of the same region, edit
that part in the bank's files; both edits are joined as long as the bank in
the program is the original one.

### Which file wins

A file is edited when its content differs from the dump's: a PNG saved again by
another editor, or a comment added to a palette, is not an edit.

| Edited | Into the ROM |
|---|---|
| nothing | the dump's bytes |
| the asset or `.decompressed.bin` | encoded again |
| `data/X.bin` | used as it is; it must still decode |
| both, same decoded bytes | `data/X.bin` |
| both, different | refused, naming the files |

After an edit of `data/X.bin`, `generate` draws the region's other file from it
and records both hashes. While that edit is there, the drawn file is not a
second one. If `data/X.bin` is lost or put back (`*.bin` files are usually not
in git, so a clone has none), the drawn file is the only copy of the edit: it
counts as yours, is kept and is built. To drop it, delete it and `generate`.

When a region's extent or format changes after one of its files was edited,
`generate` stops and names the file: the edit was made for other bytes.

Bytes that `main.asm` writes as expressions (pointer fields) cannot be changed or
moved in `data/X.bin`: the build refuses and gives the offset. What follows the
last one may change size.

- **No edit**: the gate above runs unchanged (bit-perfect `MATCH`, streams,
  symbols).
- **Edits**: a compressed region is encoded with the tool encoder of its codec
  (real compressors for Nemesis, Kosinski and Enigma; most others write
  literals only, so the region grows). A size that changes by an odd count gets one pad
  byte, so everything after it keeps its word alignment. There is no dump
  comparison: the image goes to `build/<stem>-mod.bin` (the matching output is
  not touched), the header's ROM end follows the image and the checksum is
  repaired, every edited region must hold its new bytes at its assembled label
  and decode to what its file holds, and every name in use must still be
  assembled. The report lists each edit with its file, its old and new size and
  the shift of everything after it. References to a track or
  the voices of an edited song or effect follow it. It also warns of references written
  `Name+$n` into a region that changed size: they follow its start, not what
  moved inside it. Code changes are not compared with the dump in such a build.
  `build/data/` gets the new stored and
  decompressed bytes.
- `--negative` is skipped while files are edited; it runs again once they are
  back.

Limits of this round:

- Labels follow a moved stream; numbers do not. Code operands that point
  inside a mapped region are written relative to the nearest label before
  them in that region (`Table+$4(pc,d0.w)`), so they follow. Inside a
  compressed stream there is nothing to point at, so an address there is a
  base read with a positive index and is written relative to the next region
  (`Table-$4`). A pointer stored in a region still typed `data`
  keeps the old address: type it with a fact. The shift test (below) finds
  the ones the scenarios use.
- An `align` fact keeps a region on its boundary (a Z80 bank window): any
  change of size before it moves it to the next boundary, so the image grows
  by up to that boundary. Other hardware limits are not checked: a VDP DMA
  from ROM must not cross a 128 KB boundary.
- A re-encoded stream takes another time to decode, so what the game does
  while it loads (music included) can shift by a few cycles.

## Rename

`rename OLD NEW` checks that NEW is a valid name, not a register, and not
used anywhere; replaces OLD as a whole word in every source file; renames a
unit file named after it; updates the symbols (the unit's name, or a stored
rename that is dropped again when the name returns to the derived one),
keeping pristine files pristine; and, when a fact has that name, replaces it as text in the
hand-written part of `project.yaml` (refused if that would change anything
but strings) and in every string of the map (region names and evidence), so
`recon --check` still passes. Then it runs the build gate; if the image no longer matches,
every file is restored. The files of the region in `data/` and its asset move
to the new name, edits included; a file already there stops the rename. The gate
uses the dump's bytes for all of them, so even with edited files the proof is a
`MATCH` with the dump.

## Compare

A reference listing of the same image (an interactive-disassembler export,
another project) is a cross-check, never an authority: where it disagrees
with the evidence, the evidence decides.

`compare --reference LISTING` assembles the listing with `tools/assembler`
(it must rebuild the pinned dump; the first difference is reported
otherwise) and stores an oracle in `reference.oracle`: per byte, whether
the reference treats it as an instruction (anything but `dc`/`dcb`/`ds`/
`align`/`even`/`incbin`/`cnop`), its instruction starts, its labels and its
subroutine starts, every address taken from the assembly rather than from a
label's spelling. Without `--reference` the stored oracle is used (refused if
it was built for another image). The report goes to `reference.report`:

- code bytes agreed, missed (reference code kept as data here) and extra
  (code here that the reference keeps as data);
- instruction starts agreed, and misaligned ones (a start here inside a
  reference instruction: a real decoding disagreement);
- subroutine recall and precision, and routine starts the reference labels;
- reference code labels found among the symbols;
- data region starts (every class but `code`, `vectors`, `header`) that the
  reference also labels;
- the largest missed and extra code ranges, named after the nearest
  reference subroutine (or label): where reconnaissance should go next.

The dialect says how to read the listing; fixups rewrite known export
defects in memory (the file is never modified) and are counted in the
oracle:

| Dialect | Subroutine starts | Default fixups |
|---|---|---|
| `ida` | the first label after an `S U B R O U T I N E` banner | `ida-pc-zero` |
| `plain` | none | none |

| Fixup | Rewrites |
|---|---|
| `ida-pc-zero` | `x(pc),0(aN)` to `x(pc),(aN)` (the export writes a displacement the instruction does not have) |

Defaults come from `project.yaml` `reference` (`dialect`, else `plain`;
`fixups`, else the dialect's); `--dialect`, `--fixup` and `--no-fixups`
override them when the oracle is built.

## Arguments

`args ROUTINE` (a label, or an address such as `$8192`) lists every call and
every branch to the routine and, for each register asked (`--register`,
repeatable or a comma list; default `A0`), what it may hold there. The code
regions of the map are decoded and each site is walked back
(`tools.disassembler.values`) over every path to the instructions that set
the register:

| Term | Meaning | Example |
|---|---|---|
| constant | `LEA`, `MOVE #`, `MOVEQ`, arithmetic and `(An)+`/`-(An)` steps on constants, a ROM read without index; `?` marks bits a byte or word write left unknown | `$0001D0DA`, `$????0003` |
| table entry | a read at a known base plus an index register | `L[$00A662-$4+D1.W]` |
| offset table | the base plus the signed word read from it (`ADDA.W d(An,Dx.W),An`) | `$01B036+W[$01B036+D0.W]` |
| address | `LEA d(An,Dx.W)` with a known base | `$000300+$8+D2.W` |
| RAM read | a read whose address is known but outside the ROM | `W[$FFFF02]` |
| unknown | anything else, with the reason and the instruction | `? (computed by ADDI.W #$000C,D0 from W[$FFFF02] at $0110B0)` |

Paths are joined, so a site can list several terms. A call on the way back
keeps the register only when the callee never writes it, or saves it with
`MOVEM` first and restores it right before every return. At the entry of a
routine the walk climbs to its callers, `--call-depth` levels (default 2).
An entry the records do not show (a vector, a jump-table target, a routine
that is never called, code whose address is taken, an indirect target) adds
an unknown term. A value that changes around a loop is unknown.

The terms are evidence for new facts (the base of a table of streams, a
stream loaded directly); `args` never writes the project.

## Probe

`probe` replays the declared scenarios (input files up to date; `--frames N`
stops each one early) with the emulator probes of `tools.emulator.probes`:

- `--entry ROUTINE` (a label or an address, repeatable): the registers at
  the routine's first instruction on every call and the return address at
  (A7), in `<scenario>.entries.json`;
- `--reads`: every ROM read with the instruction that made it, joined into
  spans, in `<scenario>.romreads.json`; `--read-ignore` drops a reader
  (a checksum loop reads the whole ROM);
- `--verify ROUTINE=CODEC[:SRC:DST][+OPTION=REG ...]`: each call of a decoder
  from entry to return, with its source register (default `A0`, in the ROM)
  and destination register (default `A1`, in work RAM); `+OPTION=REG` takes a
  codec option from a register at entry (`sub_0082D6=delta-enigma+base=D0`).
  A routine that restores its destination register is compared on the work
  RAM at return, over the decoded length. A call is a `match` when the codec
  decodes the source to exactly the bytes the routine wrote and consumes
  exactly the bytes it read (or that rounded up to an even address, noted
  `source pointer rounded up to a word`); otherwise `differs` (with the first different
  output byte), `does not decode`, `source not in the ROM`, `destination not
  in work RAM` or `unfinished`. Results in `<scenario>.verify.json`. This is
  the proof that a codec is the game's format (a codec checked only against
  synthetic vectors can be self-consistent and still wrong), and of every
  stream the game decoded in the run;
- `--dma`: every 68000-to-VDP DMA, rebuilt from the writes to the VDP control
  port (source, length, target, the PC that started it), with the ROM sources
  joined into spans, in `<scenario>.dma.json`. Uncompressed graphics sent by
  DMA never show up as 68000 reads.

The logs go to `probes/` next to the build output: they are derived from the
dump and the scenarios. The summary names the routine holding each call site
and reader and the map region where each span starts, and lists the values
of the `--register` registers (default `A0`):

```
attract (400 frames)
  sub_0085A2 ($0085A2): 13 calls
    from return $00B762 in sub_00B748+$1A: 11
    A0: $000795A2 x2, $00035AD0 x1, ...
  ROM reads: 131 readers, 69 spans; largest:
    $037360-$03899D (5693 bytes) read by sub_0085A2; starts in data_035AC7 (data 035AC7-0389A0)
```

A span read by a decoder inside a `data` region is a stream that no fact
types yet; `args` gives the static side of the same question. Neither writes
the project.

## Scan

`scan` lists addresses in untyped `data` regions that decode as strict
streams of a codec: suggestions for new facts, never written to the
project. The codecs tried are those of the stream facts (`--codec` to
choose others; a codec without an end marker or size cannot be measured).

Candidates come from five sources: the source of a decoder call that
`probe --verify` found to match the codec (`verified`, the strongest), a
constant a decoder of the codec receives (`argument`), the start of a span a
decoder reads in a probe run (`read`, from the `probe --reads` logs; the runs
of each routine's instructions are joined on their own, so a stream one
routine reads never merges with an adjacent one another routine reads), an
absolute address in an instruction (`code`) and a long inside a data or
table region (`pointer`).

A routine is a decoder of a codec when it receives the start of a proven
stream of that codec in a register, reads memory through that register in
its own body (a routine called after the decoder may still hold the
pointer), and every other ROM constant it gets in that register is a proven
stream or decodes too; when it reads a proven stream in a probe run; or when
`--decoder ROUTINE=CODEC[:REG]` declares it (default `A0`). Only constants in
the decoder's register count as its arguments.

A stream must stay inside its run of data regions. It ends at a boundary when
the next byte, after at most 15 bytes of `00` or `FF` padding, starts a
region, a referenced address or another candidate. Tiers:

| Tier | Meaning |
|---|---|
| `consumed` | verified, or an argument or a read of a decoder of the codec |
| `bounded` | from `code` or `pointer`, ends at a boundary, decodes to at least `--min-output` bytes (default 32) |
| `loose` | everything else that decodes; listed only with `--all` |

Two streams never overlap: a candidate that overlaps one of a better tier of
the same codec is dropped, and of two candidates of the same tier the one
that starts inside the other (an LZ stream read from its middle often
decodes to the same end). A region that
holds pointers to three or more listed candidates is reported as a pointer
group, a lead for a table fact. `--drafts` prints a stream fact under each
`consumed` candidate, to check by hand before it goes into `project.yaml`.

## Shift test

```
python -m tools.project.cli shift PROJECT ROM --at 0x000200:2 --at 0x040000:2
```

Proves that the disassembly holds no fixed address. The source tree is
copied to `build/shift/`, `dcb.b COUNT,$00` is inserted just before the line
of `main.asm` that starts each region given with `--at` (COUNT even), and the
copy is assembled (data and asset files give their dump bytes). Every label moves,
so every reference written as a label or an expression over labels follows;
a number does not. Each declared scenario is then replayed on the dump and on
the shifted image with the same inputs, and the first frame whose picture
(RGB565 rows) or audio differs is reported per scenario: `IDENTICAL` (exit 0)
means the moved image behaves as the dump for as long as the scenarios run:
what they never reach is not proven. The dump is first grown with zero bytes
to the size of the shifted image (ROM end and checksum follow), so a boot
checksum loop takes as long on both. Each replay runs in its own process.

A point is refused when the code before it falls through into the region: the
filler would run. A `data` region boundary may also cut one object in two
(the map splits where something points); filler there breaks the object and
says nothing about fixed addresses.
`--frames` caps the run length; the input files must be up to date
(`inputs`).

## Copies inside the projects

```
python -m tools.project.sync [--check] PROJECT ...
```

Run from this repository. The tools are edited only here; a project that has to
stand alone carries a copy, and this command refreshes it: the modules
`tools.project.cli` imports, the codecs `project.yaml` names and their documents, the emulator core, and the documents the project's
own text names. The sound modules come only with a project whose `project.yaml`
declares a kind or format of that driver (`mucom-`, `presmps-`). Everything else in the project's `tools/`,
and every document of `docs/` it does not need, is removed; documents that exist
only in the project stay. Tests are not copied: run them here. `--check` lists
what is out of date, changes nothing and exits 1 if there is any.

## Limits

- 68000 cartridges only (vectors, header, Mega Drive checksum).
- Scenarios replay fixed inputs from power-on; they do not react to the
  game state.
