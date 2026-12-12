; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_000A90: 000A90-000C08 (traced: reached by the static sweep)

sub_000A90:
		bset.b  #$07,$0002(a0)
		beq.w   loc_000BA4
		tst.b   ($E340).w
		beq.w   sub_004120
		cmpi.b  #$02,$0001(a0)
		beq.w   loc_000B94
		jsr     sub_00224C(pc)
		cmpi.b  #$02,d0
		beq.w   loc_000B62
		tst.b   d5
		bne.w   loc_000B62
		tst.b   $0001(a0)
		beq.s   loc_000AD0
		cmpi.b  #$01,$0001(a0)
		beq.w   loc_000B46
		rts
loc_000AD0:
		move.b  #$00,$0010(a0)
		jsr     sub_00419A(pc)
		move.l  $0020(a0),d0
		addi.l  #$00012000,d0
		bcs.s   loc_000B26
		addi.l  #$00002000,$0020(a0)
		move.b  $0031(a0),d0
		bne.s   loc_000B24
		addi.l  #$000002C0,$001C(a0)
		btst.b  #$07,$001D(a0)
		bne.s   loc_000B0E
		move.b  #$01,$0010(a0)
		jsr     sub_00419A(pc)
loc_000B0E:
		cmpi.w  #$00A8,$0014(a0)
		bcc.s   loc_000B24
		move.l  #$00000000,$001C(a0)
		move.b  #$01,$0031(a0)
loc_000B24:
		rts
loc_000B26:
		move.l  #$00000000,$0020(a0)
		move.l  #$00014000,$001C(a0)
		move.b  #$01,$0001(a0)
		move.b  #$01,$0010(a0)
		jmp     sub_00419A(pc)
loc_000B46:
		cmpi.l  #$0002C000,$001C(a0)
		bcc.s   loc_000B58
		addi.l  #$00001800,$001C(a0)
loc_000B58:
		cmpi.w  #$0140,$0014(a0)
		bcc.s   loc_000B62
		rts
loc_000B62:
		move.l  #$00000000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$02,$0001(a0)
		move.b  #$06,$0012(a0)
		move.b  #$06,$0011(a0)
		move.w  #$0004,$000E(a0)
		move.b  #$00,$0010(a0)
		jmp     sub_00419A(pc)
loc_000B94:
		cmpi.b  #$03,$0010(a0)
		beq.s   loc_000BA0
		jmp     sub_00419A(pc)
loc_000BA0:
		jmp     sub_004120(pc)
loc_000BA4:
		move.w  ($E354).w,d0
		subi.w  #$0028,d0
		move.w  d0,$0014(a0)
		move.w  ($E358).w,d0
		subi.w  #$0044,d0
		move.w  d0,$0018(a0)
		move.l  #$FFFE8000,$001C(a0)
		movea.l #data_000C08,a1
		moveq.l #$00,d0
		move.b  $0032(a0),d0
		adda.l  d0,a1
		move.b  (a1)+,d0
		swap    d0
		lsr.l   #$04,d0
		neg.l   d0
		move.l  d0,$0020(a0)
		move.b  #$04,$0024(a0)
		bset.b  #$01,$0002(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_03B95E,$000a(a0)
		move.w  #$0000,$000E(a0)
		move.b  #$00,$0010(a0)
		jmp     sub_00419A(pc)
