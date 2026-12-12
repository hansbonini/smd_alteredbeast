; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003D1C: 003D1C-003D26 (confirmed: executed in the CDL runs)

sub_003D1C:
		move.w  $002A(a0),d0
		asl.w   #$02,d0
		move.l  data_003D94(pc,d0.w),d0
