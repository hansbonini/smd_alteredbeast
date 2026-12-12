---
title: segamap
aliases: [segamap, SegaMap]
tags: [sega, mega-drive, codec, rle, compression, decompression, tilemap]
developer: Sega
---

# segamap

Byte RLE with repeat, copy and count-up commands, used for tilemaps and 16×16 block maps on the Mega Drive/Genesis. The name is descriptive; the ROMs carry no name for the format.

## Stream layout

There is no header. The stream is a sequence of commands ended by a zero byte:

- **`0x00`**: end.
- **`0x01`–`0x80`**: repeat. The next byte is written `command` times (1–128).
- **`0x81`–`0xC0`**: copy. The next `command − 0x80` bytes (1–64) are written as they are.
- **`0xC1`–`0xFF`**: count up. The next byte is written, then that byte plus one, and so on, `command − 0xC0` bytes in all (1–63). The value wraps at `0xFF`.

A **tilemap** is two such streams, one after the other: first the high byte of every name-table word, then the low byte of every word. Both decode to the same number of bytes. The commands suit the two planes: the high bytes (palette, priority, flips) are long repeats, and the low bytes (tile numbers) count up.

A **block map** is a single stream of byte indices.

## Distinguishing features

- **Size**: not stored. Each plane ends at its own zero byte, and the map's width and height come from the caller.
- **Count-up command**: no other byte RLE in this catalog has one. [tengen](tengen.md) has ascending and descending runs, but of whole words, with a different command split.
- **Builds** (same commands):
  - **Map build**: writes every second byte through `(A3)`, returns to the start plus one, and falls into the same loop for the second plane. Output goes to RAM; a separate routine sends the map to the VDP.
  - **Block build**: writes a single plane in rows of 16 bytes into a map 64 bytes wide, so the destination skips `0x30` bytes after every sixteenth byte (`D3` counts them).

## Byte signature

**Map build**: word-aligned, 70 bytes, taken from `Altered Beast (UE) (REV02) [!].gen` at `0x4B6E` (the routine entry):

```text
48 E7 00 10 61 06 4C DF 08 00 52 4B 78 00 18 18 53 44 65 30 08 84 00 07 66 0C 16 90 54 4B 51 CC
FF FA 52 48 60 E6 08 84 00 06 66 0A 16 98 54 4B 51 CC FF FA 60 D6 1E 18 16 87 52 07 54 4B 51 CC
FF F8 60 C8 4E 75
```

**Block build**: word-aligned, 82 bytes, taken from `Altered Beast (UE) (REV02) [!].gen` at `0xC5CA` (inside the routine that starts at `0xC5A8`):

```text
78 00 18 1C 53 44 65 48 08 84 00 07 66 14 16 D4 51 CB 00 08 76 0F 47 EB 00 30 51 CC FF F2 52 4C
60 DE 08 84 00 06 66 12 16 DC 51 CB 00 08 76 0F 47 EB 00 30 51 CC FF F2 60 C6 1A 1C 16 C5 52 05
51 CB 00 08 76 0F 47 EB 00 30 51 CC FF F0 60 B0 4E 75
```

## Assembly routine

**Map build** (Altered Beast). `A0` points to the stream and `A3` to the destination. The entry decodes the high bytes through a call to its own second half, restores `A3`, adds one and falls into it again for the low bytes. `D4` is the command minus one: a borrow means the end, bit 7 clear a repeat, bit 6 clear a copy, and both set a count-up.

| Field | Value |
|---|---|
| ROM | `Altered Beast (UE) (REV02) [!].gen` |
| Entry point | `0x4B6E` |
| Code range | `0x4B6E`-`0x4BB3` |

```asm
00004B6E: 48E7  MOVEM.L  A3,-(A7)
00004B72: 6106  BSR.S    $00004B7A
00004B74: 4CDF  MOVEM.L  (A7)+,A3
00004B78: 524B  ADDQ.W   #$0001,A3
00004B7A: 7800  MOVEQ.L  #$00,D4
00004B7C: 1818  MOVE.B   (A0)+,D4
00004B7E: 5344  SUBQ.W   #$0001,D4
00004B80: 6530  BCS.S    $00004BB2
00004B82: 0884  BCLR.L   #$07,D4
00004B86: 660C  BNE.S    $00004B94
00004B88: 1690  MOVE.B   (A0),(A3)
00004B8A: 544B  ADDQ.W   #$0002,A3
00004B8C: 51CC  DBF      D4,$00004B88
00004B90: 5248  ADDQ.W   #$0001,A0
00004B92: 60E6  BRA.S    $00004B7A
00004B94: 0884  BCLR.L   #$06,D4
00004B98: 660A  BNE.S    $00004BA4
00004B9A: 1698  MOVE.B   (A0)+,(A3)
00004B9C: 544B  ADDQ.W   #$0002,A3
00004B9E: 51CC  DBF      D4,$00004B9A
00004BA2: 60D6  BRA.S    $00004B7A
00004BA4: 1E18  MOVE.B   (A0)+,D7
00004BA6: 1687  MOVE.B   D7,(A3)
00004BA8: 5207  ADDQ.B   #$01,D7
00004BAA: 544B  ADDQ.W   #$0002,A3
00004BAC: 51CC  DBF      D4,$00004BA6
00004BB0: 60C8  BRA.S    $00004B7A
00004BB2: 4E75  RTS
```

**Block build** (Altered Beast). The caller passes the block column in `D2` and the destination column in `D4`; the routine finds the stream through a table of long pointers whose address is kept in RAM at `$FFB160`.

| Field | Value |
|---|---|
| ROM | `Altered Beast (UE) (REV02) [!].gen` |
| Entry point | `0xC5A8` |
| Code range | `0xC5A8`-`0xC61B` |

```asm
0000C5A8: EC42  ASR.W    #$06,D2
0000C5AA: 0242  ANDI.W   #$FFFC,D2
0000C5AE: 0244  ANDI.W   #$0300,D4
0000C5B2: E844  ASR.W    #$04,D4
0000C5B4: 47F9  LEA      ($00FF2000).L,A3
0000C5BA: 2878  MOVEA.L  ($B160).W,A4
0000C5BE: D6C4  ADDA.W   D4,A3
0000C5C0: 2878  MOVEA.L  ($B160).W,A4
0000C5C4: 2874  MOVEA.L  $00(A4,D2.W),A4
0000C5C8: 760F  MOVEQ.L  #$0F,D3
0000C5CA: 7800  MOVEQ.L  #$00,D4
0000C5CC: 181C  MOVE.B   (A4)+,D4
0000C5CE: 5344  SUBQ.W   #$0001,D4
0000C5D0: 6548  BCS.S    $0000C61A
0000C5D2: 0884  BCLR.L   #$07,D4
0000C5D6: 6614  BNE.S    $0000C5EC
0000C5D8: 16D4  MOVE.B   (A4),(A3)+
0000C5DA: 51CB  DBF      D3,$0000C5E4
0000C5DE: 760F  MOVEQ.L  #$0F,D3
0000C5E0: 47EB  LEA      $0030(A3),A3
0000C5E4: 51CC  DBF      D4,$0000C5D8
0000C5E8: 524C  ADDQ.W   #$0001,A4
0000C5EA: 60DE  BRA.S    $0000C5CA
0000C5EC: 0884  BCLR.L   #$06,D4
0000C5F0: 6612  BNE.S    $0000C604
0000C5F2: 16DC  MOVE.B   (A4)+,(A3)+
0000C5F4: 51CB  DBF      D3,$0000C5FE
0000C5F8: 760F  MOVEQ.L  #$0F,D3
0000C5FA: 47EB  LEA      $0030(A3),A3
0000C5FE: 51CC  DBF      D4,$0000C5F2
0000C602: 60C6  BRA.S    $0000C5CA
0000C604: 1A1C  MOVE.B   (A4)+,D5
0000C606: 16C5  MOVE.B   D5,(A3)+
0000C608: 5205  ADDQ.B   #$01,D5
0000C60A: 51CB  DBF      D3,$0000C614
0000C60E: 760F  MOVEQ.L  #$0F,D3
0000C610: 47EB  LEA      $0030(A3),A3
0000C614: 51CC  DBF      D4,$0000C606
0000C618: 60B0  BRA.S    $0000C5CA
0000C61A: 4E75  RTS
```

## Games

### Compatible games

- Altered Beast
- Osomatsu-kun: Hachamecha Gekijou
- Classic Collection (contains Altered Beast)

### Signature matches

Map build:

- `Altered Beast (UE) (REV02) [!].gen` at `0x4B6E`
- `Classic Collection (UE) [!].gen` at `0x104C38`
- `Osomatsu-kun - Hachamecha Gekijou (J) [c][!].gen` at `0x55A8`

Block build:

- `Altered Beast (UE) (REV02) [!].gen` at `0xC5CA`
- `Classic Collection (UE) [!].gen` at `0x10C75A`
- `Osomatsu-kun - Hachamecha Gekijou (J) [c][!].gen` at `0xB96C`
