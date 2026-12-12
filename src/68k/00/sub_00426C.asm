; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00426C: 00426C-00432A (confirmed: executed in the CDL runs)

sub_00426C:
		lea     ($B828).w,a1
		moveq.l #$06,d1
		lea     ($BA80).w,a6
		tst.w   ($B196).w
		bne.s   loc_004290
		move.w  ($00C00004).l,d3
		btst.l  #$06,d3
		bne.s   loc_004290
		cmpi.w  #$BCD8,($B156).w
		bls.s   loc_0042B4
loc_004290:
		movea.w ($B194).w,a2
		move.w  a2,d0
		sub.w   a6,d0
		beq.w   loc_0042B4
		asr.w   #$03,d0
		subq.w  #$0001,d0
		move.w  d0,d2
		movea.l a6,a0
loc_0042A4:
		move.l  (a0)+,(a1)+
		move.b  d1,-$0001(a1)
		move.l  (a0)+,(a1)+
		addq.w  #$0001,d1
		dbf     d2,loc_0042A4
		movea.l a0,a6
loc_0042B4:
		movea.w ($B156).w,a2
		move.w  a2,d0
		sub.w   a6,d0
		beq.w   loc_004324
		asr.w   #$03,d0
		subq.w  #$0001,d0
		move.w  d0,d2
		movea.l a6,a0
loc_0042C8:
		tst.w   $0002(a0)
		bpl.s   loc_0042EC
		move.l  $0004(a0),d4
		cmpi.w  #$0060,d4
		bls.s   loc_0042EC
		cmpi.w  #$01BE,d4
		bhi.s   loc_0042EC
		move.l  (a0)+,(a1)+
		move.b  d1,-$0001(a1)
		move.l  d4,(a1)+
		addq.w  #$0001,d1
		addq.w  #$0004,a0
		bra.s   loc_0042EE
loc_0042EC:
		addq.w  #$0008,a0
loc_0042EE:
		dbf     d2,loc_0042C8
		movea.l a6,a0
loc_0042F4:
		tst.w   $0002(a0)
		bmi.s   loc_004318
		move.l  $0004(a0),d4
		cmpi.w  #$0060,d4
		bls.s   loc_004318
		cmpi.w  #$01BE,d4
		bhi.s   loc_004318
		move.l  (a0)+,(a1)+
		move.b  d1,-$0001(a1)
		move.l  d4,(a1)+
		addq.w  #$0001,d1
		addq.w  #$0004,a0
		bra.s   loc_00431A
loc_004318:
		addq.w  #$0008,a0
loc_00431A:
		dbf     d0,loc_0042F4
		clr.b   -$0005(a1)
		rts
loc_004324:
		clr.w   (a1)
		clr.b   $0003(a1)
