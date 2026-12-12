; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0051C2: 0051C2-0051D6 (confirmed: executed in the CDL runs)

sub_0051C2:
		bsr.w   sub_0062BC
		move.w  #$0004,d0
		move.b  $002A(a0),d1
		move.w  #$FFE4,d2
		bra.w   loc_006554
