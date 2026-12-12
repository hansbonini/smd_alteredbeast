; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007E80: 007E80-007E9C (confirmed: executed in the CDL runs)

sub_007E80:
		bsr.w   sub_00419A
		subq.b  #$01,$0030(a0)
		beq.s   loc_007E8C
		rts
loc_007E8C:
		move.b  #$01,$0001(a0)
		move.b  #$10,$0031(a0)
		bra.w   sub_008000
