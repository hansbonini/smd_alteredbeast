; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008092: 008092-00814C (confirmed: executed in the CDL runs)

sub_008092:
		move.w  #$0006,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
loc_0080A4:
		move.l  #$00000000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$06,$0001(a0)
		move.w  #$0014,d2
		tst.b   d1
		bne.s   loc_0080C6
		move.w  #$0018,d2
loc_0080C6:
		move.w  d2,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$18,$0030(a0)
		jsr     (sub_00419A).l
		moveq.l #$a7,d7
		jsr     (sub_004AF2).l
		rts
loc_0080E6:
		move.l  #$FFFD0000,$001C(a0)
		move.b  #$07,$0001(a0)
		move.b  #$00,$0010(a0)
		move.l  #$00018000,d1
		move.w  #$0014,d2
		btst.b  #$02,$000F(a0)
		bne.s   loc_008116
		move.l  #$FFFE8000,d1
		move.w  #$0018,d2
loc_008116:
		move.l  d1,$0020(a0)
		bclr.b  #$01,$0002(a0)
		bne.s   loc_008126
		move.w  d2,$000E(a0)
loc_008126:
		bra.w   sub_00419A
loc_00812A:
		move.l  #Anim_03FB70,d1
		move.b  #$04,d2
		move.b  #$04,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$06,$0011(a0)
		move.b  #$06,$0012(a0)
