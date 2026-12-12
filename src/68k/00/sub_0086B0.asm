; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0086B0: 0086B0-0086C6 (confirmed: executed in the CDL runs)

sub_0086B0:
		bset.b  #$07,$0002(a0)
		beq.w   loc_008AAC
		lea     (sub_0086C6).l,a1
		jmp     (loc_0062CE).l
