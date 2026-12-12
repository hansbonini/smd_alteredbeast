; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00612A: 00612A-006160 (confirmed: executed in the CDL runs)

sub_00612A:
		move.b  ($B621).w,d6
		move.w  #$0010,d7
		subq.b  #$01,d6
		beq.s   loc_006142
		move.w  #$000E,d7
		subq.b  #$01,d6
		beq.s   loc_006142
		move.w  #$000C,d7
loc_006142:
		move.w  d7,d2
		btst.b  #$01,($B104).w
		bne.s   loc_006152
		jsr     (sub_004C32).l
loc_006152:
		move.w  d2,d7
		btst.b  #$02,($B104).w
		beq.w   sub_004C2C
		rts
