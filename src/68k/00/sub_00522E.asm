; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00522E: 00522E-00532C (confirmed: executed in the CDL runs)

sub_00522E:
		bsr.w   sub_00419A
		bsr.w   sub_005464
		move.w  #$0020,d1
		bsr.w   sub_00637C
		bne.s   loc_00529C
		bsr.w   sub_00224C
		bne.w   loc_0052D6
		bsr.w   sub_005464
		tst.l   $0020(a0)
		beq.s   loc_00525E
		move.w  #$0000,d1
		bsr.w   sub_0062DA
		bra.w   loc_005260
loc_00525E:
		rts
loc_005260:
		btst.b  #$02,$000F(a0)
		beq.s   loc_005282
		btst.l  #$07,d0
		bne.s   loc_005278
		move.l  #$FFFFC000,$0020(a0)
		rts
loc_005278:
		addq.w  #$0004,$000E(a0)
		jmp     (sub_00419A).l
loc_005282:
		btst.l  #$07,d0
		beq.s   loc_005292
		move.l  #$00004000,$0020(a0)
		rts
loc_005292:
		subq.w  #$0004,$000E(a0)
		jmp     (sub_00419A).l
loc_00529C:
		addi.w  #$0010,$000E(a0)
		move.b  #$04,$0001(a0)
		move.l  #$00000000,$001C(a0)
		move.b  #$02,$0011(a0)
		move.b  #$02,$0012(a0)
		move.b  #$00,$0010(a0)
		move.b  #$20,$0030(a0)
		move.l  #$00000000,$0020(a0)
		jmp     (sub_00419A).l
loc_0052D6:
		cmpi.b  #$01,d0
		beq.s   loc_00529C
		cmpi.b  #$03,d0
		beq.w   loc_005392
		addi.w  #$0020,$000E(a0)
		move.b  #$06,$0001(a0)
		move.b  #$02,$0011(a0)
		move.b  #$02,$0012(a0)
		move.b  #$00,$0010(a0)
		move.b  #$18,$0030(a0)
		move.l  #$00000000,$0020(a0)
		move.l  #$00000000,$001C(a0)
		bsr.w   sub_00532C
		jsr     (sub_00419A).l
		moveq.l #$a7,d7
		jsr     (sub_004AF2).l
		rts
