; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007D28: 007D28-007D3E (confirmed: executed in the CDL runs)

sub_007D28:
		bset.b  #$07,$0002(a0)
		beq.w   loc_00812A
		lea     (sub_007D3E).l,a1
		jmp     (loc_0062CE).l
