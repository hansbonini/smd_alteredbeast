; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007EE4: 007EE4-007F22 (confirmed: executed in the CDL runs)

sub_007EE4:
		addi.l  #$00006000,$001C(a0)
		cmpi.w  #$0120,$0014(a0)
		bcc.s   loc_007EF6
		rts
loc_007EF6:
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcs.s   loc_007F08
		rts
loc_007F08:
		move.b  #$10,$0031(a0)
		move.l  #$00000000,$001C(a0)
		andi.l  #$FFF00000,$0014(a0)
		bra.w   sub_00814C
