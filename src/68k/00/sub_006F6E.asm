; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006F6E: 006F6E-006F82 (confirmed: executed in the CDL runs)

sub_006F6E:
		bsr.w   sub_0062BC
		move.w  #$0008,d0
		move.b  $002A(a0),d1
		move.w  #$FFF0,d2
		bra.w   loc_006554
