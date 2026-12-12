; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004FFC: 004FFC-005012 (confirmed: executed in the CDL runs)

sub_004FFC:
		bset.b  #$07,$0002(a0)
		beq.w   loc_005146
		lea     (sub_005012).l,a1
		jmp     (loc_0062CE).l
