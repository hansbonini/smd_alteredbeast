; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00BAA6: 00BAA6-00BAB2 (confirmed: executed in the CDL runs)

sub_00BAA6:
		subq.w  #$0001,($B150).w
		bne.s   loc_00BAB0
		addq.b  #$04,($B152).w
loc_00BAB0:
		rts
