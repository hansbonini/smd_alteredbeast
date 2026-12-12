; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0087CA: 0087CA-0087FA (confirmed: executed in the CDL runs)

sub_0087CA:
		jsr     (sub_00224C).l
		bne.w   loc_0088EA
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcc.w   loc_0088C8
		subq.b  #$01,$0034(a0)
		bne.w   sub_00419A
		neg.l   $0020(a0)
		move.b  #$01,$0001(a0)
		rts
