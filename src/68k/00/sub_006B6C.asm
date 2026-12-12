; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006B6C: 006B6C-006B82 (confirmed: executed in the CDL runs)

sub_006B6C:
		bsr.w   sub_00224C
		bne.w   loc_006CB0
		subq.b  #$01,$0034(a0)
		beq.w   loc_006B9E
		jmp     (sub_00419A).l
