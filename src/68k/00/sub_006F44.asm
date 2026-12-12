; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006F44: 006F44-006F5A (confirmed: executed in the CDL runs)

sub_006F44:
		bset.b  #$07,$0002(a0)
		beq.w   loc_00712E
		lea     (sub_006F5A).l,a1
		jmp     (loc_0062CE).l
