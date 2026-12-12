; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003B46: 003B46-003B50 (confirmed: executed in the CDL runs)

sub_003B46:
		moveq.l #$F0,d0
		move.w  ($B172).w,d1
		moveq.l #$10,d2
		moveq.l #$01,d3
