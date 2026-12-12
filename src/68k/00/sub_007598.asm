; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007598: 007598-0075AA (confirmed: executed in the CDL runs)

sub_007598:
		addi.l  #$00008000,$001C(a0)
		subq.b  #$01,$0036(a0)
		beq.w   sub_004120
		rts
