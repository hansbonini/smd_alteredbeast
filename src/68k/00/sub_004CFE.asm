; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004CFE: 004CFE-004DDA (confirmed: executed in the CDL runs)

sub_004CFE:
		bset.b  #$07,$0002(a0)
		beq.s   loc_004D4E
		tst.b   $0001(a0)
		bne.s   loc_004D40
		bsr.w   sub_00625A
		bsr.w   sub_00419A
		tst.b   $0038(a0)
		beq.s   loc_004D20
		subq.b  #$01,$0038(a0)
		rts
loc_004D20:
		bsr.w   sub_00224C
		bne.s   loc_004D28
		rts
loc_004D28:
		bclr.b  #$05,$0002(a1)
		bset.b  #$03,$0003(a1)
		moveq.l #$B5,d7
		jsr     (sub_004AF2).l
		bra.w   sub_004120
loc_004D40:
		addi.l  #$00004000,$001C(a0)
		bsr.w   sub_00419A
		rts
loc_004D4E:
		bset.b  #$00,$0002(a0)
		move.b  #$20,$0013(a0)
		andi.l  #$FFFF0000,$0018(a0)
		move.l  #Anim_03F0E6,$000a(a0)
		move.b  #$00,$0010(a0)
		move.w  #$0000,$000E(a0)
		move.b  #$08,$0011(a0)
		move.b  #$08,$0012(a0)
		move.l  #$FFFFC000,$001C(a0)
		move.w  #$8080,$0034(a0)
		move.b  #$20,$0013(a0)
		move.b  #$10,$0038(a0)
		jsr     (sub_00419A).l
		tst.b   $0001(a0)
		bne.s   loc_004DAA
		rts
loc_004DAA:
		move.l  #$FFFB0000,$001C(a0)
		addi.l  #$FFE00000,$0014(a0)
		move.l  #$00044000,d1
		tst.b   $002A(a0)
		beq.s   loc_004DCC
		move.l  #$00030000,d1
loc_004DCC:
		move.l  d1,$0020(a0)
		moveq.l #$BA,d7
		jsr     (sub_004AF2).l
		rts
