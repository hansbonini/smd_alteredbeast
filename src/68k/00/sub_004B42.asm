; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004B42: 004B42-004B58 (confirmed: executed in the CDL runs)

sub_004B42:
		move.w  d6,d5
		lsr.w   #$04,d5
		bsr.w   sub_004B58
		move.w  d5,d7
		move.w  d6,d5
		bsr.w   sub_004B58
		swap    d7
		move.w  d5,d7
		rts
