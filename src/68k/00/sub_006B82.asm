; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006B82: 006B82-006B94 (confirmed: executed in the CDL runs)

sub_006B82:
		addi.l  #$00008000,$001C(a0)
		subq.b  #$01,$0034(a0)
		beq.w   loc_006B9E
		rts
