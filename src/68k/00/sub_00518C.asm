; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00518C: 00518C-0051A2 (confirmed: executed in the CDL runs)

sub_00518C:
		bset.b  #$07,$0002(a0)
		beq.w   loc_0054EA
		lea     (sub_0051A2).l,a1
		jmp     (loc_0062CE).l
