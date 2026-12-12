; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00A81C: 00A81C-00A82C (confirmed: executed in the CDL runs)

sub_00A81C:
		move.b  d0,($B154).w
		andi.w  #$F8FF,sr
loc_00A824:
		move.b  ($B154).w,d0
		bne.s   loc_00A824
		rts
