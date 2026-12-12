; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007382: 007382-00747A (confirmed: executed in the CDL runs)

sub_007382:
		bsr.w   sub_00642E
		beq.s   loc_007396
		cmpi.b  #$02,d0
		beq.s   loc_0073A6
		move.l  #$00000000,$0020(a0)
loc_007396:
		move.w  #$0000,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcs.s   loc_0073A6
		rts
loc_0073A6:
		move.l  #$00000000,$001C(a0)
		andi.l  #$FFF00000,$0014(a0)
		move.b  #$01,$0031(a0)
		move.b  #$02,$0001(a0)
		move.l  #$00000000,$0020(a0)
		rts
loc_0073CC:
		btst.b  #$05,$0003(a1)
		bne.w   loc_007472
		cmpi.b  #$02,d0
		beq.s   loc_0073E4
		cmpi.b  #$03,d0
		beq.s   loc_007426
		rts
loc_0073E4:
		move.w  #$001C,d2
		tst.b   d1
		bne.s   loc_0073F0
		move.w  #$0020,d2
loc_0073F0:
		move.w  d2,$000E(a0)
		move.b  #$06,$0001(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		move.b  #$20,$0031(a0)
		bclr.b  #$01,$0002(a0)
		move.l  #$00000000,$0020(a0)
		moveq.l #$a7,d7
		jsr     (sub_004AF2).l
		bra.w   sub_00419A
loc_007426:
		move.b  d1,$002A(a0)
		move.b  #$00,$0001(a0)
		move.l  #$FFFC0000,$001C(a0)
		move.b  #$10,$0031(a0)
		move.l  #$00020000,d2
		move.w  #$001C,d3
		tst.b   d1
		bne.s   loc_007456
		move.w  #$0020,d3
		move.l  #$FFFE0000,d2
loc_007456:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		bsr.w   sub_00747A
		bra.w   sub_00419A
loc_007472:
		bsr.w   sub_00747A
		bra.w   loc_0064E4
