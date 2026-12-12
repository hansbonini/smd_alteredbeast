; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00188E: 00188E-001A2C (traced: reached by the static sweep)

sub_00188E:
		bset.b  #$07,$0002(a0)
		beq.w   loc_0019C6
		tst.b   ($E340).w
		beq.w   sub_004120
		cmpi.b  #$02,$0001(a0)
		beq.s   loc_00190A
		jsr     sub_00224C(pc)
		bne.s   loc_00190A
		tst.b   d5
		bne.s   loc_00190A
		jsr     sub_00623A(pc)
		jsr     (sub_00075A).l
		move.w  #$0000,$000E(a0)
		btst.b  #$07,$0021(a0)
		bne.s   loc_0018D0
		move.w  #$0008,$000E(a0)
loc_0018D0:
		jsr     sub_00419A(pc)
		move.b  $0001(a0),d0
		beq.s   loc_00194E
		cmpi.w  #$0120,$0014(a0)
		bcs.s   loc_0018EA
		move.b  #$01,$0039(a0)
		bra.s   loc_0018F8
loc_0018EA:
		move.b  #$00,$0039(a0)
		cmpi.b  #$20,$0034(a0)
		bne.s   loc_001908
loc_0018F8:
		move.b  #$20,$0036(a0)
		move.b  #$00,$0001(a0)
		jmp     loc_001A12(pc)
loc_001908:
		rts
loc_00190A:
		bset.b  #$07,$0037(a0)
		beq.s   loc_001924
		subq.b  #$01,$0036(a0)
		beq.w   loc_00191C
		rts
loc_00191C:
		subq.b  #$01,($E37F).w
		jmp     sub_004120(pc)
loc_001924:
		move.l  #$00000000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0001(a0)
		move.b  #$08,$0036(a0)
		addq.w  #$0004,$000E(a0)
		jmp     sub_00419A(pc)
loc_00194E:
		subq.b  #$01,$0036(a0)
		beq.s   loc_001956
		rts
loc_001956:
		move.w  #$0030,d1
		jsr     sub_00637C(pc)
		bne.s   loc_00196E
		move.b  #$20,$0036(a0)
		move.b  #$00,$0001(a0)
		rts
loc_00196E:
		move.w  #$0000,$000E(a0)
		move.l  #$FFFF4000,$0020(a0)
		btst.l  #$07,d0
		beq.s   loc_001990
		move.w  #$0008,$000E(a0)
		move.l  #$0000C000,$0020(a0)
loc_001990:
		tst.b   $0039(a0)
		bne.s   loc_0019BC
		move.b  #$01,$0001(a0)
		move.l  #$00040000,$001C(a0)
		move.l  #$FFFFE000,$0030(a0)
		move.w  #$2020,$0034(a0)
		move.b  #$01,$0039(a0)
		jmp     sub_00419A(pc)
loc_0019BC:
		move.b  #$20,$0036(a0)
		jmp     sub_00419A(pc)
loc_0019C6:
		move.w  ($E354).w,d0
		addi.w  #$FFD0,d0
		move.w  d0,$0014(a0)
		move.w  ($E358).w,d0
		addi.w  #$FFF0,d0
		move.w  d0,$0018(a0)
		move.l  #Anim_03F030,$000a(a0)
		move.b  #$08,$0012(a0)
		move.b  #$08,$0011(a0)
		move.b  #$20,$0036(a0)
		move.l  #$FFFF4000,$0020(a0)
		bset.b  #$00,$0002(a0)
		bset.b  #$01,$0002(a0)
		move.b  #$02,$0024(a0)
loc_001A12:
		move.l  #$FFFFE000,$0030(a0)
		move.w  #$1818,$0034(a0)
		move.l  #$00018000,$001C(a0)
		jmp     sub_00419A(pc)
