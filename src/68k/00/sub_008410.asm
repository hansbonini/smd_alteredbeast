; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008410: 008410-008426 (confirmed: executed in the CDL runs)

sub_008410:
		bset.b  #$07,$0002(a0)
		beq.w   loc_008680
		lea     (sub_008426).l,a1
		jmp     (loc_0062CE).l
