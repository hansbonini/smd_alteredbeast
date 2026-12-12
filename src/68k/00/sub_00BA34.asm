; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00BA34: 00BA34-00BA42 (confirmed: executed in the CDL runs)

sub_00BA34:
		subq.w  #$0001,($B282).w
		bne.s   loc_00BA32
		subi.w  #$0010,($B280).w
		bmi.s   loc_00BA2E
