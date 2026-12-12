; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007A9A: 007A9A-007AB0 (confirmed: executed in the CDL runs)

sub_007A9A:
		bset.b  #$07,$0002(a0)
		beq.w   loc_007CE4
		lea     (sub_007AB0).l,a1
		jmp     (loc_0062CE).l
