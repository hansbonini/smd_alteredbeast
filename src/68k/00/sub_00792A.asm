; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00792A: 00792A-00793A (confirmed: executed in the CDL runs)

sub_00792A:
		bsr.w   sub_00419A
		jsr     (sub_00224C).l
		bne.w   loc_0079C2
		rts
