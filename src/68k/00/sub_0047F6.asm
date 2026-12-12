; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0047F6: 0047F6-00480A (confirmed: executed in the CDL runs)

sub_0047F6:
		move.l  d7,($00C00004).l
loc_0047FC:
		move.b  (a6)+,d6
		beq.s   loc_004808
		move.w  d6,($00C00000).l
		bra.s   loc_0047FC
loc_004808:
		rts
