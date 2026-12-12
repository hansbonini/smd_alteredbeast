; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008892: 008892-0088BA (confirmed: executed in the CDL runs)

sub_008892:
		addi.l  #$00008000,$001C(a0)
		subq.b  #$01,$0034(a0)
		beq.s   loc_0088A2
		rts
loc_0088A2:
		subi.w  #$0010,$000E(a0)
		move.b  #$01,$0001(a0)
		move.l  #$00000000,$001C(a0)
		bra.w   sub_00419A
