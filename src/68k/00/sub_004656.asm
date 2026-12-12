; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004656: 004656-004668 (confirmed: executed in the CDL runs)

sub_004656:
		move.l  d7,($00C00004).l
loc_00465C:
		move.w  (a6)+,($00C00000).l
		dbf     d6,loc_00465C
		rts
