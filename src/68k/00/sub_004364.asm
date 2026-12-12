; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004364: 004364-004386 (confirmed: executed in the CDL runs)

sub_004364:
		move.w  #$BA80,($B156).w
		movea.w ($B176).w,a0
		tst.b   (a0)
		beq.s   loc_004384
		jsr     (sub_008DC8).l
		tst.b   (a0)
		beq.s   loc_004384
		jsr     sub_0041D2(pc)
		bra.w   sub_00426C
loc_004384:
		rts
