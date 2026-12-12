; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C332: 00C332-00C33E (confirmed: executed in the CDL runs)

sub_00C332:
		eor.l   d4,d2
		move.l  d2,(a4)
		subq.w  #$0001,a5
		move.w  a5,d4
		bne.s   loc_00C310
		bra.s   sub_00C352
