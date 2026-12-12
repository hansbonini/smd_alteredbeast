; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00756A: 00756A-007580 (confirmed: executed in the CDL runs)

sub_00756A:
		bset.b  #$07,$0002(a0)
		beq.w   loc_0077C2
		lea     (sub_007580).l,a1
		jmp     (loc_0062CE).l
