; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00467A: 00467A-004696 (confirmed: executed in the CDL runs)

sub_00467A:
		move.l  #$40000010,d7
		moveq.l #$28,d6
loc_004682:
		moveq.l #$00,d5
		move.l  d7,($00C00004).l
loc_00468A:
		move.w  d5,($00C00000).l
		dbf     d6,loc_00468A
		rts
