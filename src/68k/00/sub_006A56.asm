; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006A56: 006A56-006A6A (confirmed: executed in the CDL runs)

sub_006A56:
		bsr.w   sub_0062BC
		move.w  #$0008,d0
		move.b  $002A(a0),d1
		move.w  #$FFE8,d2
		bra.w   loc_006554
