; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007280: 007280-0072F8 (confirmed: executed in the CDL runs)

sub_007280:
		subq.b  #$01,$0030(a0)
		beq.s   loc_0072A8
		bsr.w   sub_00419A
		bsr.w   sub_00642E
		beq.s   loc_007296
		cmpi.b  #$02,d0
		beq.s   loc_0072A6
loc_007296:
		move.w  #$0000,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcc.w   loc_00748C
loc_0072A6:
		rts
loc_0072A8:
		neg.l   $0020(a0)
		move.b  #$20,$0030(a0)
		move.b  #$01,$0001(a0)
		tst.b   $0032(a0)
		bne.s   loc_0072C0
		rts
loc_0072C0:
		subq.b  #$01,$0033(a0)
		beq.s   loc_0072C8
		rts
loc_0072C8:
		move.b  #$04,$0033(a0)
		move.b  #$20,$0031(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$08,$0001(a0)
		addi.w  #$0020,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		bra.w   sub_00419A
