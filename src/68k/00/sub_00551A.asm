; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00551A: 00551A-005530 (confirmed: executed in the CDL runs)

sub_00551A:
		bset.b  #$07,$0002(a0)
		beq.w   loc_00572A
		lea     (sub_005530).l,a1
		jmp     (loc_0062CE).l
