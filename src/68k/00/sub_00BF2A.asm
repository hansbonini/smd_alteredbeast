; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00BF2A: 00BF2A-00BF3C (confirmed: executed in the CDL runs)

sub_00BF2A:
		bsr.s   sub_00BF3E
		lea     Text_00BF70(pc),a6
		bsr.w   sub_0047F0
		bsr.w   sub_0046DC
		andi.w  #$F8FF,sr
