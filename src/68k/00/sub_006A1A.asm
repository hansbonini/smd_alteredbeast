; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006A1A: 006A1A-006A3A (confirmed: executed in the CDL runs)

sub_006A1A:
		bset.b  #$07,$0002(a0)
		beq.w   loc_006D94
		tst.b   $0001(a0)
		beq.s   loc_006A2E
		bsr.w   sub_006D56
loc_006A2E:
		lea     (sub_006A3A).l,a1
		jmp     (loc_0062CE).l
