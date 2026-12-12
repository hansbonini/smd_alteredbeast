; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0023B2: 0023B2-00253A (confirmed: executed in the CDL runs)

sub_0023B2:
		lea     -$0100(a3),a2
		btst.b  #$01,$0002(a0)
		beq.s   loc_0023F0
		moveq.l #$00,d0
		move.b  $0005(a0),d0
		lsl.w   #$03,d0
		lea     data_002676(pc),a5
		adda.l  d0,a5
		move.w  $0018(a0),d0
		add.w   (a5)+,d0
		cmp.w   (a2)+,d0
		bcc.s   loc_0023EC
		add.w   (a5)+,d0
		cmp.w   (a2)+,d0
		bcs.s   loc_0023EC
		move.w  $0014(a0),d0
		add.w   (a5)+,d0
		cmp.w   (a2)+,d0
		bcc.s   loc_0023EC
		add.w   (a5)+,d0
		cmp.w   (a2)+,d0
		bcc.s   loc_002422
loc_0023EC:
		lea     -$0100(a3),a2
loc_0023F0:
		moveq.l #$00,d0
		move.b  $0004(a0),d0
		lsl.w   #$03,d0
		lea     data_002676(pc),a5
		adda.l  d0,a5
		move.w  $0018(a0),d0
		add.w   (a5)+,d0
		cmp.w   (a2)+,d0
		bcc.s   loc_00241E
		add.w   (a5)+,d0
		cmp.w   (a2)+,d0
		bcs.s   loc_00241E
		move.w  $0014(a0),d0
		add.w   (a5)+,d0
		cmp.w   (a2)+,d0
		bcc.s   loc_00241E
		add.w   (a5)+,d0
		cmp.w   (a2)+,d0
		bcc.s   loc_002428
loc_00241E:
		moveq.l #$00,d0
		rts
loc_002422:
		moveq.l #$01,d5
		moveq.l #$00,d0
		bra.s   loc_00243E
loc_002428:
		moveq.l #$01,d0
		cmpi.b  #$08,(a0)
		beq.s   loc_002478
		moveq.l #$00,d1
		move.w  $0018(a0),d7
		cmp.w   $0018(a3),d7
		bcs.s   loc_00243E
		moveq.l #$01,d1
loc_00243E:
		bset.b  #$02,$0003(a3)
		move.w  $0018(a0),d7
		cmp.w   $0018(a3),d7
		bcs.s   loc_002454
		bclr.b  #$02,$0003(a3)
loc_002454:
		btst.b  #$01,$0002(a0)
		bne.s   loc_00247A
		cmpi.b  #$26,$0000(a0)
		beq.s   loc_00246C
		cmpi.b  #$22,$0000(a0)
		bne.s   loc_002472
loc_00246C:
		bclr.b  #$02,$0003(a3)
loc_002472:
		bset.b  #$05,$0002(a3)
loc_002478:
		rts
loc_00247A:
		cmpi.b  #$08,$0000(a0)
		bne.s   loc_002488
		moveq.l #$01,d0
		bra.w   loc_002478
loc_002488:
		cmpi.b  #$0A,$0000(a0)
		bcs.s   loc_00249E
		cmpi.b  #$1D,$0000(a0)
		bcc.s   loc_00249E
		bclr.b  #$01,$0002(a0)
loc_00249E:
		bset.b  #$04,$0002(a3)
		move.w  $0018(a0),d0
		cmp.w   $0018(a3),d0
		bcc.s   loc_0024B4
		bset.b  #$02,$0003(a3)
loc_0024B4:
		cmpa.w  #$D040,a3
		beq.s   loc_0024C2
		bset.b  #$03,($B15C).w
		bra.s   loc_0024C8
loc_0024C2:
		bset.b  #$04,($B15C).w
loc_0024C8:
		move.b  -$00F0(a3),d7
		move.b  d7,d6
		sub.b   $0024(a0),d7
		bls.s   loc_0024E8
		move.b  d7,-$00F0(a3)
		eor.b   d7,d6
		btst.l  #$02,d6
		beq.s   loc_0024E6
		bset.b  #$06,$0002(a3)
loc_0024E6:
		rts
loc_0024E8:
		clr.b   -$00F0(a3)
		bset.b  #$06,$0002(a3)
		bset.b  #$03,$0002(a3)
		rts
loc_0024FA:
		cmpi.b  #$20,(a0)
		bcs.s   loc_002518
		cmpi.b  #$25,(a0)
		bcc.s   loc_002518
		btst.b  #$00,($B615).w
		beq.s   loc_002512
		moveq.l #$00,d0
		rts
loc_002512:
		bset.b  #$00,($B615).w
loc_002518:
		moveq.l #$00,d1
		move.w  $0018(a0),d7
		cmp.w   $0018(a3),d7
		bcs.s   loc_002526
		moveq.l #$01,d1
loc_002526:
		move.b  $0033(a3),d7
		sub.b   d7,$0025(a0)
		bcs.s   loc_002536
		beq.s   loc_002536
		moveq.l #$02,d0
		rts
loc_002536:
		moveq.l #$03,d0
		rts
