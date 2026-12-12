; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00558E: 00558E-0055C0 (confirmed: executed in the CDL runs)

sub_00558E:
		cmpi.w  #$0098,$0014(a0)
		bcs.w   sub_00419A
		cmpi.w  #$0132,$0014(a0)
		bcc.w   sub_00419A
		move.l  #$00000000,$001C(a0)
		move.b  #$03,$0001(a0)
		move.b  #$60,$0030(a0)
		moveq.l #$A9,d7
		jsr     (sub_004AF2).l
		rts
