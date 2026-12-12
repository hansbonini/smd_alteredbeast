; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00A86E: 00A86E-00A892 (confirmed: executed in the CDL runs)

sub_00A86E:
		bsr.w   sub_0045BE
		bsr.w   sub_00467A
		bsr.w   sub_0045CC
		bsr.w   sub_0045EE
		bsr.w   sub_0045F8
		bsr.w   sub_004606
		move.l  #$40000000,d7
		moveq.l #$0F,d6
		bra.w   loc_004682
