; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00856A: 00856A-00857A (confirmed: executed in the CDL runs)

sub_00856A:
		subq.b  #$01,$0030(a0)
		beq.s   loc_008572
		rts
loc_008572:
		move.b  $0031(a0),$0001(a0)
		rts
