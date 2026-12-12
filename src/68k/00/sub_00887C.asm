; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00887C: 00887C-008892 (confirmed: executed in the CDL runs)

sub_00887C:
		subq.b  #$01,$0034(a0)
		beq.s   loc_008884
		rts
loc_008884:
		subi.w  #$0010,$000E(a0)
		move.b  #$01,$0001(a0)
		rts
