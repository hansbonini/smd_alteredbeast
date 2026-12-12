; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C3BA: 00C3BA-00C3CA (confirmed: executed in the CDL runs)

sub_00C3BA:
		move.w  d6,d7
		sub.w   d0,d7
		move.w  d5,d1
		lsr.w   d7,d1
		add.w   d0,d0
		and.w   data_00C3AA-$2(pc,d0.w),d1
		rts
