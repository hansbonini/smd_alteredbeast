---
title: nemesis
aliases: [nemesis, Nemesis compression]
tags: [sega, mega-drive, codec, huffman, compression, decompression, tile-data]
developer: Sega
---

# nemesis

A Huffman-coded nybble-run compression format used for Mega Drive tile data. It encodes four-bit pixel values as run-length pairs, using a custom Huffman codebook that assigns variable-length codes to repeated nibble values.

## Stream layout

The stream begins at byte 0:

- **Bytes 0–1** (big-endian): header word. Bit 15 enables XOR/delta mode; the low 15 bits specify the number of output tiles. Each tile produces eight 32-bit longwords (32 bytes of 4bpp pixel data). A zero tile count produces empty output.

- **Bytes 2 onward — codebook**: entries are read until a `0xFF` terminator byte:
  - A byte with bit 7 set (`0x80–0xFF`): sets the current nibble value to the low four bits (`byte & 0x0F`).
  - Otherwise: the high nibble (`byte >> 4`) encodes a run length of `(high nibble & 7) + 1` repetitions; the low four bits (`byte & 0x0F`) specify how many bits (1–8) the following code byte occupies. The next byte is the Huffman code, placed in the high bits of a 256-entry lookup table.

- **Bitstream**: the remaining bytes form an MSB-first bitstream decoded against the codebook table:
  - Reading proceeds bit by bit, most significant bit first.
  - A six-bit pattern `111111` is an explicit-run escape: read three bits for a length minus one, then four bits for the raw nibble value.
  - Other bit patterns match a table entry that specifies a nibble value and a repeat count.

- **Output**: decoded nibbles are packed eight per 32-bit big-endian longword (MSB nibble first). If XOR mode is enabled, each completed longword is XORed with a running 32-bit accumulator before being written. Output ends when the specified number of tiles has been produced.

## Byte signature

**Primary (decode loop)** (word-aligned, 64 bytes):

```text
3E 06 51 47 32 05 EE 69 0C 01 00 FC 64 3E 02 41 00 FF D2 41 10 31 10 00 48 80 9C 40 0C 46 00 09
64 06 50 46 E1 45 1A 18 12 31 10 01 30 01 02 41 00 0F 02 40 00 F0 E8 48 E9 8C 88 01 53 43 66 06
```

**Secondary (code-table builder variant)** (word-aligned, 20 bytes):

```text
34 18 D4 42 64 04 D6 FC 00 0A E5 4A 3A 42 76 08 74 00 78 00
```

The primary signature was taken from `Alien Storm (W) [!].gen` at `0x13A4` (inside the routine that starts at `0x135A`).

**Core (all builds)**: word-aligned, 8 bytes — the start of the decode loop (`MOVE.W D6,D7` / `SUBQ.W #8,D7` / `MOVE.W D5,D1` / `LSR.W D7,D1`). It also matches builds that order the `CMPI`/`ANDI` that follow differently, such as Gain Ground, Pulseman, Magical Taruruuto-Kun and Tougiou King Colossus:

```text
3E 06 51 47 32 05 EE 69
```

## Assembly routine

Sega's standard Nemesis decoder. `0x135A` writes rows to the VDP data port, while `0x136E` writes rows to RAM; both share the header parsing at `0x1376`. Bit 15 of the header selects the XOR-mode row writers (`A3 + 0x0A`). The code-table builder at `0x1448` fills the 256-entry lookup table at `$CA00`. The row writers at `0x141C`, `0x1426`, `0x1432` and `0x143C` are entered through `JMP (A3)`.

| Field | Value |
|---|---|
| ROM | `Alien Storm (W) [!].gen` |
| Entry point | `0x135A` |
| Code range | `0x135A`-`0x1495` |

```asm
0000135A: 48E7  MOVEM.L  D0-D7/A0-A3/A5,-(A7)
0000135E: 47FA  LEA      $0000141C(PC),A3
00001362: 49F9  LEA      ($00C00000).L,A4
00001368: 2940  MOVE.L   D0,$0004(A4)
0000136C: 6008  BRA.S    $00001376
0000136E: 48E7  MOVEM.L  D0-D7/A0-A3/A5,-(A7)
00001372: 47FA  LEA      $00001432(PC),A3
00001376: 43F8  LEA      ($CA00).W,A1
0000137A: 3418  MOVE.W   (A0)+,D2
0000137C: D442  ADD.W    D2,D2
0000137E: 6404  BCC.S    $00001384
00001380: 47EB  LEA      $000A(A3),A3
00001384: D442  ADD.W    D2,D2
00001386: D442  ADD.W    D2,D2
00001388: 3A42  MOVEA.W  D2,A5
0000138A: 7608  MOVEQ.L  #$08,D3
0000138C: 7400  MOVEQ.L  #$00,D2
0000138E: 7800  MOVEQ.L  #$00,D4
00001390: 4EBA  JSR      $00001448(PC)
00001394: 1A18  MOVE.B   (A0)+,D5
00001396: E145  ASL.W    #$08,D5
00001398: 1A18  MOVE.B   (A0)+,D5
0000139A: 7C10  MOVEQ.L  #$10,D6
0000139C: 6106  BSR.S    $000013A4
0000139E: 4CDF  MOVEM.L  (A7)+,D0-D7/A0-A3/A5
000013A2: 4E75  RTS
000013A4: 3E06  MOVE.W   D6,D7
000013A6: 5147  SUBQ.W   #$0008,D7
000013A8: 3205  MOVE.W   D5,D1
000013AA: EE69  LSR.W    D7,D1
000013AC: 0C01  CMPI.B   #$FC,D1
000013B0: 643E  BCC.S    $000013F0
000013B2: 0241  ANDI.W   #$00FF,D1
000013B6: D241  ADD.W    D1,D1
000013B8: 1031  MOVE.B   $00(A1,D1.W),D0
000013BC: 4880  EXT.W    D0
000013BE: 9C40  SUB.W    D0,D6
000013C0: 0C46  CMPI.W   #$0009,D6
000013C4: 6406  BCC.S    $000013CC
000013C6: 5046  ADDQ.W   #$0008,D6
000013C8: E145  ASL.W    #$08,D5
000013CA: 1A18  MOVE.B   (A0)+,D5
000013CC: 1231  MOVE.B   $01(A1,D1.W),D1
000013D0: 3001  MOVE.W   D1,D0
000013D2: 0241  ANDI.W   #$000F,D1
000013D6: 0240  ANDI.W   #$00F0,D0
000013DA: E848  LSR.W    #$04,D0
000013DC: E98C  LSL.L    #$04,D4
000013DE: 8801  OR.B     D1,D4
000013E0: 5343  SUBQ.W   #$0001,D3
000013E2: 6606  BNE.S    $000013EA
000013E4: 4ED3  JMP      (A3)
000013E6: 7800  MOVEQ.L  #$00,D4
000013E8: 7608  MOVEQ.L  #$08,D3
000013EA: 51C8  DBF      D0,$000013DC
000013EE: 60B4  BRA.S    $000013A4
000013F0: 5D46  SUBQ.W   #$0006,D6
000013F2: 0C46  CMPI.W   #$0009,D6
000013F6: 6406  BCC.S    $000013FE
000013F8: 5046  ADDQ.W   #$0008,D6
000013FA: E145  ASL.W    #$08,D5
000013FC: 1A18  MOVE.B   (A0)+,D5
000013FE: 5F46  SUBQ.W   #$0007,D6
00001400: 3205  MOVE.W   D5,D1
00001402: EC69  LSR.W    D6,D1
00001404: 3001  MOVE.W   D1,D0
00001406: 0241  ANDI.W   #$000F,D1
0000140A: 0240  ANDI.W   #$0070,D0
0000140E: 0C46  CMPI.W   #$0009,D6
00001412: 64C6  BCC.S    $000013DA
00001414: 5046  ADDQ.W   #$0008,D6
00001416: E145  ASL.W    #$08,D5
00001418: 1A18  MOVE.B   (A0)+,D5
0000141A: 60BE  BRA.S    $000013DA
0000141C: 2884  MOVE.L   D4,(A4)
0000141E: 534D  SUBQ.W   #$0001,A5
00001420: 380D  MOVE.W   A5,D4
00001422: 66C2  BNE.S    $000013E6
00001424: 4E75  RTS
00001426: B982  EOR.L    D4,D2
00001428: 2882  MOVE.L   D2,(A4)
0000142A: 534D  SUBQ.W   #$0001,A5
0000142C: 380D  MOVE.W   A5,D4
0000142E: 66B6  BNE.S    $000013E6
00001430: 4E75  RTS
00001432: 28C4  MOVE.L   D4,(A4)+
00001434: 534D  SUBQ.W   #$0001,A5
00001436: 380D  MOVE.W   A5,D4
00001438: 66AC  BNE.S    $000013E6
0000143A: 4E75  RTS
0000143C: B982  EOR.L    D4,D2
0000143E: 28C2  MOVE.L   D2,(A4)+
00001440: 534D  SUBQ.W   #$0001,A5
00001442: 380D  MOVE.W   A5,D4
00001444: 66A0  BNE.S    $000013E6
00001446: 4E75  RTS
00001448: 1018  MOVE.B   (A0)+,D0
0000144A: 0C00  CMPI.B   #$FF,D0
0000144E: 6602  BNE.S    $00001452
00001450: 4E75  RTS
00001452: 3E00  MOVE.W   D0,D7
00001454: 1018  MOVE.B   (A0)+,D0
00001456: 6BF2  BMI.S    $0000144A
00001458: 1200  MOVE.B   D0,D1
0000145A: 0247  ANDI.W   #$000F,D7
0000145E: 0241  ANDI.W   #$0070,D1
00001462: 8E41  OR.W     D1,D7
00001464: 0240  ANDI.W   #$000F,D0
00001468: 1200  MOVE.B   D0,D1
0000146A: E149  LSL.W    #$08,D1
0000146C: 8E41  OR.W     D1,D7
0000146E: 7208  MOVEQ.L  #$08,D1
00001470: 9240  SUB.W    D0,D1
00001472: 660A  BNE.S    $0000147E
00001474: 1018  MOVE.B   (A0)+,D0
00001476: D040  ADD.W    D0,D0
00001478: 3387  MOVE.W   D7,$00(A1,D0.W)
0000147C: 60D6  BRA.S    $00001454
0000147E: 1018  MOVE.B   (A0)+,D0
00001480: E368  LSL.W    D1,D0
00001482: D040  ADD.W    D0,D0
00001484: 7A01  MOVEQ.L  #$01,D5
00001486: E36D  LSL.W    D1,D5
00001488: 5345  SUBQ.W   #$0001,D5
0000148A: 3387  MOVE.W   D7,$00(A1,D0.W)
0000148E: 5440  ADDQ.W   #$0002,D0
00001490: 51CD  DBF      D5,$0000148A
00001494: 60BE  BRA.S    $00001454
```

## Games

### Compatible games

Known compatible titles: 6-Pak, Alien Storm, Altered Beast, Arcade Legends Sega Mega Drive, Arcade Legends Street Fighter II' Special Champion Edition, ATP Tour Championship Tennis, Ayrton Senna's Super Monaco GP II, Bare Knuckle - Ikari no Tekken, Castle of Illusion Starring Mickey Mouse, Cyberball, Daimakaimura ~ Ghouls'n Ghosts, ESWAT - City under Siege, Ghostbusters, Golden Axe II, Golden Axe III, Mega Games 2, Mega Games 3, Mega Games 6, Mega Games 6 Vol. 2, Mega Games 6 Vol. 3, Mighty Morphin Power Rangers - The Movie, MUSHA - Metallic Uniframe Super Hybrid Armor, Phantasy Star II, Phantasy Star III - Generations of Doom, Phantasy Star IV, Pier Solar and the Great Architects, QuackShot Starring Donald Duck, Rambo III, Sega Sports 1, Senjou no Ookami II ~ Mercs, Shadow Dancer - The Secret of Shinobi, Sonic & Knuckles, Sonic Classic Heroes, Sonic Compilation ~ Sonic Classics, Sonic The Hedgehog, Sonic The Hedgehog 2, Sonic The Hedgehog 3, Sonic 3D, Sonic 4 in 1 (Natsumi), Sports Talk Baseball, Streets of Rage 3, Strider, Super Hang-On, Super Monaco GP, Tecmo Super Bowl, Tecmo Super Bowl II - Special Edition, Tecmo Super Bowl III - Final Edition, The Disney Collection, Virtua Racing, Wimbledon Championship Tennis, World of Illusion Starring Mickey Mouse and Donald Duck, Wrestle War

### Signature matches

Primary (decode loop): 78 hit(s) across 52 ROM file(s) of 972 scanned:

- `Alien Storm (W) [!].gen` at `0x13A4`
- `ATP Tour Championship Tennis (U) [!].gen` at `0x1202`
- `Ayrton Senna's Super Monaco GP II (U) [!].gen` at `0xCDCC`
- `Bare Knuckle III (J) [T-ENG].bin` at `0x246E`
- `Castle of Illusion Starring Mickey Mouse (UE) [!].gen` at `0x7FBF8`
- `Chou Yakyuu Miracle Nine (J) [!].gen` at `0x1170`
- `Classic Collection (UE) [!].gen` at `0x1E16CC`
- `Disney Collection - Castle of Illusion & Quack Shot (E) [!].gen` at `0x60CC6`
- `Disney Collection - Castle of Illusion & Quack Shot (E) [!].gen` at `0x7FBF8`
- `Disney Collection - Castle of Illusion & Quack Shot (E) [!].gen` at `0x820E6`
- `ESWAT Cyber Police - City Under Siege (U) [!].gen` at `0x320F0`
- `Genesis 6-Pak (U) [!].gen` at `0xA34A`
- `Genesis 6-Pak (U) [!].gen` at `0xA16B0`
- `Genesis 6-Pak (U) [!].gen` at `0x188188`
- `Genesis 6-Pak (U) [!].gen` at `0x281446`
- `Ghouls 'N Ghosts (UE) (REV02) [!].gen` at `0xB72`
- `Golden Axe II (W) [!].gen` at `0x72D5C`
- `Golden Axe III (J) [!].gen` at `0xFFB7A`
- `Mega Games 10 (Brazil).bin` at `0xA5910`
- `Mega Games 10 (Brazil).bin` at `0x188188`
- `Mega Games 10 (Brazil).bin` at `0x281446`
- `Mega Games 10 (Brazil).bin` at `0x30A354`
- `Mega Games 10 (Brazil).bin` at `0x38087A`
- `Mega Games 2 (E) [!].gen` at `0x9AE`
- `Mega Games 2 (E) [!].gen` at `0x881CC`
- `Mega Games 3 (E) [!].gen` at `0x809D2`
- `Mega Games 3 (E) [!].gen` at `0x10136A`
- `Mega Games 3 (E) [!].gen` at `0x18086C`
- `Mega Games 6 (Vol 1) (E) [!].gen` at `0xA34A`
- `Mega Games 6 (Vol 1) (E) [!].gen` at `0x188188`
- ... and 48 more match(es).

Secondary (code-table builder variant): 7 hit(s) across 7 ROM file(s) of 972 scanned:

- `Altered Beast (UE) (REV02) [!].gen` at `0xC2BC`
- `Classic Collection (UE) [!].gen` at `0x10C436`
- `CyberBall (W) [!].gen` at `0x480`
- `Ghostbusters (W) (REV01) [!].gen` at `0xA976`
- `M.U.S.H.A (U) [!].gen` at `0x44A0`
- `Mercs (W) [!].gen` at `0xA236`
- `Rambo III (W) (REV01) [!].gen` at `0x4F4`

Core (all builds): 82 hit(s) across 56 ROM file(s) of 972 scanned:

- `Alien Storm (W) [!].gen` at `0x13A4`
- `ATP Tour Championship Tennis (U) [!].gen` at `0x1202`
- `Ayrton Senna's Super Monaco GP II (U) [!].gen` at `0xCDCC`
- `Bare Knuckle III (J) [T-ENG].bin` at `0x246E`
- `Castle of Illusion Starring Mickey Mouse (UE) [!].gen` at `0x7FBF8`
- `Chou Yakyuu Miracle Nine (J) [!].gen` at `0x1170`
- `Classic Collection (UE) [!].gen` at `0x1E16CC`
- `Disney Collection - Castle of Illusion & Quack Shot (E) [!].gen` at `0x60CC6`
- `Disney Collection - Castle of Illusion & Quack Shot (E) [!].gen` at `0x7FBF8`
- `Disney Collection - Castle of Illusion & Quack Shot (E) [!].gen` at `0x820E6`
- `ESWAT Cyber Police - City Under Siege (U) [!].gen` at `0x320F0`
- `Gain Ground (UE) [c][!].gen` at `0x4B2C`
- `Genesis 6-Pak (U) [!].gen` at `0xA34A`
- `Genesis 6-Pak (U) [!].gen` at `0xA16B0`
- `Genesis 6-Pak (U) [!].gen` at `0x188188`
- `Genesis 6-Pak (U) [!].gen` at `0x281446`
- `Ghouls 'N Ghosts (UE) (REV02) [!].gen` at `0xB72`
- `Golden Axe II (W) [!].gen` at `0x72D5C`
- `Golden Axe III (J) [!].gen` at `0xFFB7A`
- `Magical Taruruuto-Kun (J) [!].gen` at `0x254`
- `Mega Games 10 (Brazil).bin` at `0xA5910`
- `Mega Games 10 (Brazil).bin` at `0x188188`
- `Mega Games 10 (Brazil).bin` at `0x281446`
- `Mega Games 10 (Brazil).bin` at `0x30A354`
- `Mega Games 10 (Brazil).bin` at `0x38087A`
- `Mega Games 2 (E) [!].gen` at `0x9AE`
- `Mega Games 2 (E) [!].gen` at `0x881CC`
- `Mega Games 3 (E) [!].gen` at `0x809D2`
- `Mega Games 3 (E) [!].gen` at `0x10136A`
- `Mega Games 3 (E) [!].gen` at `0x18086C`
- ... and 52 more match(es).
