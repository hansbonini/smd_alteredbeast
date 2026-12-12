; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004C7A: 004C7A-004CBA (confirmed: executed in the CDL runs)

sub_004C7A:
		movea.l ($B168).w,a0
		move.w  ($B214).w,d0
		cmp.w   (a0)+,d0
		bhi.w   loc_004CB8
		move.w  (a0)+,d1
loc_004C8A:
		move.w  (a0)+,d2
		cmp.w   ($B12C).w,d2
		bls.s   loc_004C96
		addq.l  #$08,a0
		bra.s   loc_004CB0
loc_004C96:
		bsr.s   sub_004CBA
		move.w  (a0)+,(a6)
		move.w  (a0)+,$002A(a6)
		moveq.l #$00,d0
		move.w  (a0)+,d0
		swap    d0
		add.l   ($B214).w,d0
		move.l  d0,$0018(a6)
		move.w  (a0)+,$0014(a6)
loc_004CB0:
		dbf     d1,loc_004C8A
		move.l  a0,($B168).w
loc_004CB8:
		rts
