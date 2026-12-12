; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00BAB2: 00BAB2-00BC8C (confirmed: executed in the CDL runs)

sub_00BAB2:
		subq.w  #$0001,($B282).w
		beq.s   loc_00BACC
		lea     Palette_00BD06(pc),a6
		btst.b  #$01,($B283).w
		beq.s   loc_00BAC8
		lea     Palette_00BD10(pc),a6
loc_00BAC8:
		jmp     sub_0047B0(pc)
loc_00BACC:
		move.w  #$005A,($B150).w
		addq.b  #$04,($B152).w
		rts
loc_00BAD8:
		ori.w   #$0700,sr
		move.l  #$87000000,($FE20).w
		jsr     sub_0048FA(pc)
		move.w  #$0001,($FE1C).w
		bsr.w   sub_0046E4
		bsr.w   sub_00A86E
		move.w  #$9200,($00C00004).l
		bsr.w   sub_00480A
		move.w  #$012C,($B150).w
		clr.w   ($FE14).w
		clr.b   ($B18E).w
		clr.b   ($B152).w
		clr.w   ($B280).w
		move.w  #$000A,($B282).w
		move.l  #$44200002,d7
		lea     Tiles_00BD72(pc),a6
		move.w  #$004F,d6
		jsr     sub_004656(pc)
		move.l  #$64000000,($00C00004).l
		moveq.l #$1F,d0
loc_00BB3C:
		move.w  #$0000,($00C00000).l
		dbf     d0,loc_00BB3C
		move.w  #$2430,($B108).w
		move.w  #$0400,($B106).w
		move.l  #$46000002,($00C00004).l
		lea     (Segard_024000).l,a0
		bsr.w   sub_0046F4
		move.l  #$44000002,($00C00004).l
		moveq.l #$0F,d0
		moveq.l #$00,d1
loc_00BB76:
		move.w  d1,($00C00000).l
		dbf     d0,loc_00BB76
		move.l  #$50000003,($00C00004).l
		lea     (Nem_04C600).l,a0
		bsr.w   sub_00C29C
		move.l  #$40000000,($00C00004).l
		lea     (Segard_04D64E).l,a0
		bsr.w   sub_0046F4
		move.l  #$60000002,($00C00004).l
		lea     (Segard_04D24E).l,a0
		bsr.w   sub_0046F4
		lea     ($00FF1000).l,a3
		lea     (Segamap_04D0AE).l,a0
		jsr     sub_004B6E(pc)
		move.l  #$71800002,d7
		move.w  #$0027,d6
		move.w  #$000E,d5
		lea     ($00FF1000).l,a6
		jsr     sub_0046BA(pc)
		move.l  #$78860002,d7
		move.w  #$0020,d6
		move.w  #$0003,d5
		lea     (Map_04CD18).l,a6
		jsr     sub_0046BA(pc)
		lea     Text_00BC8E(pc),a6
		bsr.w   sub_0047F0
		move.w  #$4400,d6
		lea     Text_00BCA4(pc),a6
		bsr.w   sub_0047F4
		lea     ($00FF0000).l,a3
		lea     (Segamap_04CE20).l,a0
		jsr     sub_004B6E(pc)
		move.l  #$41000003,d7
		moveq.l #$27,d6
		moveq.l #$13,d5
		lea     ($00FF0000).l,a6
		jsr     sub_0046BA(pc)
		lea     ($A000).w,a0
		moveq.l #$04,d1
loc_00BC3A:
		lea     (Map_04D1E2).l,a1
		moveq.l #$05,d2
loc_00BC42:
		moveq.l #$04,d3
loc_00BC44:
		moveq.l #$08,d4
		movea.l a1,a2
loc_00BC48:
		move.w  (a2)+,(a0)+
		dbf     d4,loc_00BC48
		dbf     d3,loc_00BC44
		movea.l a2,a1
		dbf     d2,loc_00BC42
		dbf     d1,loc_00BC3A
		move.l  #$60000003,d7
		moveq.l #$2C,d6
		moveq.l #$1B,d5
		lea     ($A000).w,a6
		jsr     sub_0046BA(pc)
		andi.w  #$F8FF,sr
		lea     Palette_00BCB4(pc),a6
		bsr.w   sub_0047B0
		lea     Palette_00BCC4(pc),a6
		bsr.w   sub_0047B0
		bsr.w   sub_00A81A
		bsr.w   sub_0046DC
		rts
