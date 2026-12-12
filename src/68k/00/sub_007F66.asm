; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007F66: 007F66-008000 (confirmed: executed in the CDL runs)

sub_007F66:
		addi.l  #$00004000,$001C(a0)
		btst.b  #$07,$001D(a0)
		beq.s   loc_007F78
		rts
loc_007F78:
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcs.s   loc_007F8A
		rts
loc_007F8A:
		move.b  #$10,$0031(a0)
		move.l  #$00000000,$001C(a0)
		andi.l  #$FFF00000,$0014(a0)
		bra.w   sub_00814C
loc_007FA4:
		move.l  #$FFFB0000,$001C(a0)
		move.b  #$02,$0001(a0)
		move.b  #$00,$0010(a0)
		btst.b  #$07,$0025(a1)
		bne.w   sub_00419A
		cmpi.w  #$0120,$0014(a1)
		bcc.s   loc_007FE6
		cmpi.w  #$0120,$0014(a0)
		bcs.w   sub_00419A
		move.l  #$FFF90000,$001C(a0)
		move.b  #$04,$0001(a0)
		bra.w   sub_00419A
loc_007FE6:
		cmpi.w  #$0120,$0014(a0)
		bcc.w   sub_00419A
		move.b  #$05,$0001(a0)
		move.l  #$00000000,$001C(a0)
		rts
