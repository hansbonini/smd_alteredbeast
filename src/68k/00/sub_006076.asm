; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006076: 006076-00612A (confirmed: executed in the CDL runs)

sub_006076:
		move.w  #$0001,($B196).w
		move.w  #$0013,d5
		movea.l #data_00619A,a2
		moveq.l #$00,d4
		move.b  #$00,d3
		move.b  #$01,d2
loc_006090:
		jsr     (sub_004CBA).l
		move.b  d2,$0034(a6)
		move.b  #$00,d2
		move.b  #$1E,$0000(a6)
		move.w  $0014(a0),$0014(a6)
		move.w  (a2)+,d4
		add.w   d4,$0014(a6)
		move.w  $0018(a0),$0018(a6)
		move.w  (a2)+,d4
		add.w   d4,$0018(a6)
		move.w  (a2)+,$0030(a6)
		move.w  (a2)+,$0032(a6)
		move.b  #$04,d6
		neg.b   d3
		tst.b   d3
		beq.s   loc_0060D2
		move.b  #$06,d6
loc_0060D2:
		move.b  d6,$0011(a6)
		dbf     d5,loc_006090
		rts
loc_0060DC:
		bsr.w   sub_006160
		jsr     (sub_0048C0).l
		moveq.l #$C1,d7
		jsr     (sub_004AF2).l
		cmpi.w  #$0001,($FE14).w
		beq.s   loc_00610A
		add.w   d1,$0014(a0)
		add.w   d2,$0018(a0)
		bsr.w   sub_006076
		bsr.w   sub_00612A
		bra.w   sub_004120
loc_00610A:
		add.w   d1,($E354).w
		add.w   d2,($E358).w
		jsr     (sub_004120).l
		lea     ($E340).w,a0
		bsr.w   sub_006076
		jsr     (sub_004120).l
		lea     ($E380).w,a0
