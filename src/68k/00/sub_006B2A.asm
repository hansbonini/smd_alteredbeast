; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006B2A: 006B2A-006B48 (confirmed: executed in the CDL runs)

sub_006B2A:
		bsr.w   sub_00224C
		bne.w   loc_006CB0
		subq.b  #$01,$0034(a0)
		beq.w   loc_006B9E
		move.w  #$0038,d1
		bsr.w   sub_0062DA
		bne.w   loc_006C26
		rts
