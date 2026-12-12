; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005764: 005764-00577A (confirmed: executed in the CDL runs)

sub_005764:
		bset.b  #$07,$0002(a0)
		beq.w   loc_005BE0
		lea     (sub_00577A).l,a1
		jmp     (loc_0062CE).l
