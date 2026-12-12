; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_009318: 009318-0094CC (confirmed: executed in the CDL runs)

sub_009318:
		bset.b  #$07,$0002(a0)
		beq.w   loc_00946E
		cmpi.b  #$05,$0001(a0)
		beq.s   loc_00935E
		bsr.w   sub_009B6E
		cmpi.b  #$04,$0001(a0)
		beq.s   loc_00936C
		cmpi.b  #$03,$0001(a0)
		beq.s   loc_009398
		bsr.w   sub_00419A
		tst.b   $0001(a0)
		beq.w   loc_00942C
		cmpi.b  #$01,$0001(a0)
		beq.w   loc_0093FE
		cmpi.b  #$02,$0001(a0)
		beq.s   loc_0093BA
		rts
loc_00935E:
		subq.b  #$01,$003A(a0)
		bne.s   loc_00936A
		move.b  #$10,($B140).w
loc_00936A:
		rts
loc_00936C:
		lea     ($B600).w,a1
		move.w  #$0008,d0
loc_009374:
		move.l  #$00000000,(a1)+
		dbf     d0,loc_009374
		move.b  #$22,($D024).w
		move.b  #$22,($D064).w
		move.b  #$05,$0001(a0)
		move.b  #$80,$003A(a0)
		rts
loc_009398:
		cmpi.b  #$03,$0010(a0)
		bne.s   loc_0093B6
		move.b  #$00,$0010(a0)
		move.w  #$000C,$000E(a0)
		move.b  #$04,$0001(a0)
		subq.w  #$0008,$0014(a0)
loc_0093B6:
		bra.w   sub_00419A
loc_0093BA:
		cmpi.w  #$0138,$0014(a0)
		bcc.s   loc_0093C4
		rts
loc_0093C4:
		move.w  #$FFBC,d7
		bsr.w   sub_004B1A
		move.b  #$03,$0001(a0)
		move.b  #$00,$0010(a0)
		move.w  #$0008,$000E(a0)
		move.l  #$00000000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$06,$0012(a0)
		move.b  #$06,$0011(a0)
		bra.w   sub_00419A
loc_0093FE:
		bsr.w   sub_00623A
		move.b  $0035(a0),d0
		cmp.b   $0034(a0),d0
		bne.s   loc_00942A
		neg.l   $0020(a0)
		bchg.b  #$02,$000F(a0)
		subq.b  #$01,$0038(a0)
		bne.s   loc_00942A
		move.b  #$02,$0001(a0)
		move.l  #$00010000,$001C(a0)
loc_00942A:
		rts
loc_00942C:
		subq.b  #$01,$0039(a0)
		beq.s   loc_00943C
		move.w  #$0001,d5
		jmp     (loc_00077A).l
loc_00943C:
		move.b  #$01,$0001(a0)
		move.w  #$0004,$000E(a0)
		move.l  #$00014000,$0020(a0)
		move.l  #$00010000,$001C(a0)
		move.l  #$FFFFFC00,$0030(a0)
		move.w  #$8080,$0034(a0)
		move.b  #$04,$0038(a0)
		rts
loc_00946E:
		move.w  #$FF88,d7
		bsr.w   sub_004AC6
		move.w  #$01C8,$0018(a0)
		move.w  #$0100,$0014(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_05FD2E,$000a(a0)
		move.b  #$04,$0012(a0)
		move.b  #$04,$0011(a0)
		move.b  #$00,$0010(a0)
		move.w  #$0000,$000E(a0)
		move.w  #$0140,$0036(a0)
		move.w  #$0120,$0034(a0)
		move.w  #$0080,$0030(a0)
		move.w  #$0078,$0032(a0)
		move.b  #$B6,$0039(a0)
		jmp     (sub_00419A).l
