; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006F8A: 006F8A-006F98 (confirmed: executed in the CDL runs)

sub_006F8A:
		move.l  $0030(a0),$0020(a0)
		bsr.w   sub_007098
		bra.w   loc_00705A
