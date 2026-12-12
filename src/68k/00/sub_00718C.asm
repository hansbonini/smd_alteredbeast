; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00718C: 00718C-0071A2 (confirmed: executed in the CDL runs)

sub_00718C:
		bset.b  #$07,$0002(a0)
		beq.w   loc_007516
		lea     (sub_0071A2).l,a1
		jmp     (loc_0062CE).l
