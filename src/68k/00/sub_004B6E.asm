; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004B6E: 004B6E-004B7A (confirmed: executed in the CDL runs)

sub_004B6E:
		movem.l a3,-(a7)
		bsr.s   sub_004B7A
		movem.l (a7)+,a3
		addq.w  #$0001,a3
