; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00769E: 00769E-0077B0 (confirmed: executed in the CDL runs)

sub_00769E:
		subq.b  #$01,$0036(a0)
		bne.w   sub_00419A
		move.b  #$20,$0036(a0)
		move.w  #$0014,d2
		move.l  #$FFFE0000,d3
		btst.b  #$02,$000F(a0)
		beq.s   loc_0076C8
		move.w  #$0018,d2
		move.l  #$00020000,d3
loc_0076C8:
		move.w  d2,$000E(a0)
		move.l  d3,$0020(a0)
		rts
loc_0076D2:
		subq.b  #$01,d0
		bne.s   loc_0076FE
		move.l  #$FFFC0000,d2
		tst.b   d1
		beq.s   loc_0076E6
		move.l  #$00040000,d2
loc_0076E6:
		move.l  d2,$0020(a0)
		move.b  $0001(a0),$0037(a0)
		move.b  #$04,$0001(a0)
		move.b  #$08,$003A(a0)
		rts
loc_0076FE:
		bsr.w   sub_0062BC
		move.l  #$FFFE0000,d2
		move.w  #$0020,d3
		tst.b   d1
		beq.s   loc_00771A
		move.l  #$00020000,d2
		move.w  #$001C,d3
loc_00771A:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		move.l  #$FFFC0000,$001C(a0)
		move.b  #$00,$0001(a0)
		move.b  #$40,$0036(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		bsr.w   sub_0077B0
		jsr     (sub_00419A).l
		moveq.l #$B6,d7
		jsr     (sub_004AF2).l
loc_007754:
		jsr     (sub_004CBA).l
		move.b  #$18,$0000(a6)
		move.b  #$05,$0001(a6)
		move.w  #$0014,$000E(a6)
		move.b  #$00,$0010(a6)
		move.l  #$FFFE8000,$001C(a6)
		move.l  #$FFFE0000,$0020(a6)
		move.w  $0014(a0),$0014(a6)
		move.w  $0018(a0),$0018(a6)
		move.b  #$08,$0011(a6)
		move.b  #$08,$0012(a6)
		move.b  #$0C,$0036(a6)
		bset.b  #$07,$0002(a6)
		move.l  #Anim_04068C,$000a(a6)
		rts
