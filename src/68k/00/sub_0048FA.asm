; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0048FA: 0048FA-00491C (confirmed: executed in the CDL runs)

sub_0048FA:
		move.w  #$0100,($00A11100).l
		move.w  #$0000,($00A11200).l
		moveq.l #$09,d0
loc_00490C:
		nop
		dbf     d0,loc_00490C
		move.w  #$0100,($00A11200).l
		bra.s   loc_00492E
