; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C328: 00C328-00C332 (confirmed: executed in the CDL runs)

sub_00C328:
		move.l  d4,(a4)
		subq.w  #$0001,a5
		move.w  a5,d4
		bne.s   loc_00C310
		bra.s   sub_00C352
