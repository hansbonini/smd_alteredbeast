; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00A5D4: 00A5D4-00A712 (confirmed: executed in the CDL runs)

sub_00A5D4:
		move.b  ($00A10001).l,d0
		andi.b  #$0F,d0
		beq.s   loc_00A5EA
		move.l  #$53454741,($00A14000).l
loc_00A5EA:
		bsr.w   sub_00A83A
		movea.l #$000001A4,a0
		move.l  (a0),d1
		addq.l  #$01,d1
		movea.l #$00000200,a0
		sub.l   a0,d1
		asr.l   #$01,d1
		move.w  d1,d2
		subq.w  #$0001,d2
		swap    d1
		moveq.l #$00,d0
loc_00A60A:
		add.w   (a0)+,d0
		dbf     d2,loc_00A60A
		dbf     d1,loc_00A60A
		cmp.w   ($018E).w,d0
		beq.s   loc_00A632
		bsr.w   sub_00A83A
loc_00A61E:
		move.l  #$C0000000,($00C00004).l
		move.w  #$0E00,($00C00000).l
		bra.s   loc_00A61E
loc_00A632:
		btst.b  #$06,($00A1000D).l
		bne.w   loc_00A668
		lea     ($FE00).w,a6
		moveq.l #$00,d7
		move.w  #$007F,d6
loc_00A648:
		move.l  d7,(a6)+
		dbf     d6,loc_00A648
		move.w  #$030C,($FE06).w
		lea     ($FE08).w,a6
		move.l  #$00000003,(a6)+
		move.l  #$00020001,(a6)+
		move.w  #$0000,(a6)+
loc_00A668:
		move.l  #sub_00A76A,($b100).w
		lea     ($B000).w,a0
		move.w  #$0F7F,d0
loc_00A678:
		clr.l   (a0)+
		dbf     d0,loc_00A678
		jsr     (sub_0048F2).l
		bsr.w   sub_004824
		bsr.w   sub_0044FC
		move.l  #$40000000,d7
		move.w  #$001F,d6
		bsr.w   sub_004614
		andi.w  #$F8FF,sr
loc_00A69E:
		cmpi.b  #$88,($B141).w
		bne.s   loc_00A6EA
		tst.w   ($FE1A).w
		bne.s   loc_00A6EA
		moveq.l #$00,d0
		btst.b  #$01,($B104).w
		bne.s   loc_00A6BA
		move.w  ($B144).w,d0
loc_00A6BA:
		btst.b  #$02,($B104).w
		bne.s   loc_00A6C6
		or.w    ($B146).w,d0
loc_00A6C6:
		btst.l  #$07,d0
		beq.s   loc_00A6DE
		lea     ($00A01D09).l,a1
		not.b   ($B143).w
		beq.s   loc_00A6DA
		subq.w  #$0001,a1
loc_00A6DA:
		jsr     sub_00488E(pc)
loc_00A6DE:
		tst.b   ($B143).w
		beq.s   loc_00A6EA
		jsr     sub_00A81A(pc)
		bra.s   loc_00A69E
loc_00A6EA:
		clr.b   ($B143).w
		move.b  ($B140).w,d0
		cmpi.b  #$FF,d0
		beq.w   loc_00A702
		ori.w   #$FF00,d0
		move.w  d0,($B140).w
loc_00A702:
		move.b  ($B141).w,d0
		andi.l  #$0000007C,d0
		jsr     sub_00A712(pc,d0.w)
		bra.s   loc_00A69E
