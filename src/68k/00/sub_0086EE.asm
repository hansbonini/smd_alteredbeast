; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0086EE: 0086EE-008712 (confirmed: executed in the CDL runs)

sub_0086EE:
		addi.l  #$00008000,$001C(a0)
		subq.b  #$01,$0034(a0)
		beq.s   loc_0086FE
		rts
loc_0086FE:
		bsr.w   sub_0062BC
		move.w  #$0000,d0
		move.b  $002A(a0),d1
		move.w  #$FFE4,d2
		bra.w   loc_006554
