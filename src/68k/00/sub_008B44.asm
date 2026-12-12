; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008B44: 008B44-008D16 (confirmed: executed in the CDL runs)

sub_008B44:
		bset.b  #$00,($B605).w
		beq.s   loc_008B7A
		bsr.w   sub_004364
		bsr.w   sub_008D16
		btst.b  #$02,($B605).w
		bne.s   loc_008B60
		jmp     sub_00A81A(pc)
loc_008B60:
		move.b  #$00,($B605).w
		move.l  #$00000000,($B606).w
		move.l  #$00000000,($B60A).w
		jmp     sub_00B384(pc)
loc_008B7A:
		ori.w   #$0700,sr
		bsr.w   sub_00480A
		move.w  #$9200,($00C00004).l
		clr.w   ($B198).w
		move.w  #$9200,($00C00004).l
		bsr.w   sub_0046E4
		clr.w   ($B800).w
		move.w  #$0005,($B802).w
		move.l  #$40000003,d7
		move.w  #$0DFF,d6
		jsr     sub_004614(pc)
		move.l  #$60000003,d7
		move.w  #$0DFF,d6
		jsr     sub_004614(pc)
		lea     (TransformTable).l,a1
		moveq.l #$00,d0
		move.w  ($B174).w,d0
		andi.w  #$000F,d0
		lsl.w   #$02,d0
		adda.l  d0,a1
		movea.l (a1),a1
		move.l  a1,($B606).w
		adda.l  #$00000002,a1
		movem.l a1,-(a7)
		movea.l (a1),a6
		bsr.w   sub_0047B6
		movem.l (a7)+,a1
		moveq.l #$00,d0
		move.b  -$0002(a1),d0
		lsl.w   #$02,d0
		adda.l  d0,a1
		move.l  #$40200000,($00C00004).l
		movea.l (a1)+,a0
		movem.l a1,-(a7)
		bsr.w   sub_0046F4
		movem.l (a7)+,a1
		move.l  #$4D000000,($00C00004).l
		movea.l (a1)+,a0
		movem.l a1,-(a7)
		bsr.w   sub_0046F4
		movem.l (a7)+,a1
		jsr     sub_004CBA(pc)
		move.w  a6,($B176).w
		move.b  #$2F,$0000(a6)
		move.l  (a1)+,$000A(a6)
		move.l  #$64000001,($00C00004).l
		lea     (Segard_058562).l,a0
		bsr.w   sub_0046F4
		lea     (Palette_058552).l,a6
		bsr.w   sub_0047B6
		lea     ($A000).w,a3
		lea     (Segamap_059938).l,a0
		jsr     sub_004B6E(pc)
		move.l  #$42000003,d7
		move.w  #$0027,d6
		move.w  #$0013,d5
		lea     ($A000).w,a6
		jsr     sub_0046BA(pc)
		move.l  #$5C000001,($00C00004).l
		lea     (Segard_059A74).l,a0
		bsr.w   sub_0046F4
		lea     (Palette_059A64).l,a6
		bsr.w   sub_0047B6
		clr.w   ($B080).w
		move.w  #$0005,d3
		lea     ($A000).w,a3
loc_008CA6:
		move.w  #$0003,d2
		lea     (Map_059E88).l,a1
loc_008CB0:
		move.w  #$0004,d1
loc_008CB4:
		movea.l a1,a2
		move.w  #$0007,d0
loc_008CBA:
		move.w  (a2)+,(a3)+
		dbf     d0,loc_008CBA
		dbf     d1,loc_008CB4
		movea.l a2,a1
		dbf     d2,loc_008CB0
		dbf     d3,loc_008CA6
		move.l  #$60000003,d7
		move.w  #$0027,d6
		move.w  #$0017,d5
		lea     ($A000).w,a6
		jsr     sub_0046BA(pc)
		move.w  ($B174).w,d7
		addq.b  #$01,d7
		bsr.w   sub_004A8E
		bsr.w   sub_004364
		jsr     sub_00A81A(pc)
		move.b  #$01,($B60A).w
		move.b  #$00,($B60B).w
		bset.b  #$00,($B14A).w
		bsr.w   sub_008D84
		bsr.w   sub_0046DC
		moveq.l #$82,d7
		bra.w   sub_004AC6
