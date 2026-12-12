; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003168: 003168-003240 (confirmed: executed in the CDL runs)

sub_003168:
		clr.l   $001C(a0)
		bclr.b  #$03,$0003(a0)
		beq.s   loc_003190
		cmpi.w  #$0003,$002A(a0)
		bcs.w   loc_0036C2
		moveq.l #$12,d7
		cmpa.w  #$D000,a0
		beq.s   loc_00318C
		jsr     sub_004C2C(pc)
		bra.s   loc_003190
loc_00318C:
		jsr     sub_004C32(pc)
loc_003190:
		move.w  ($B190).w,d0
		btst.l  #$06,d0
		bne.w   loc_003206
		btst.l  #$04,d0
		bne.w   loc_003246
		cmpi.w  #$0006,$002A(a0)
		beq.w   loc_003818
		jsr     sub_003BB6(pc)
		bcc.w   loc_003314
		move.w  ($B190).w,d0
		beq.w   loc_003108
		btst.l  #$05,d0
		bne.w   loc_0032FA
		btst.l  #$09,d0
		bne.w   loc_0032E4
		btst.l  #$0A,d0
		beq.s   loc_0031E6
		bset.b  #$00,$0025(a0)
		jsr     sub_003D1C(pc)
		bcc.s   loc_003200
		beq.w   loc_003108
		rts
loc_0031E6:
		btst.l  #$0B,d0
		beq.w   loc_003108
loc_0031EE:
		bclr.b  #$00,$0025(a0)
		bsr.w   sub_003D1C
		bcc.s   loc_003200
		beq.w   sub_00315C
		rts
loc_003200:
		moveq.l #$08,d0
		jmp     sub_003CA4(pc)
loc_003206:
		bsr.w   sub_003C50
		move.b  #$0A,$0032(a0)
		move.b  #$02,$0024(a0)
		moveq.l #$0C,d0
		jsr     sub_003C9A(pc)
loc_00321C:
		moveq.l #$AD,d7
		jsr     sub_004B1A(pc)
		cmpi.w  #$0003,$002A(a0)
		bls.w   loc_003234
		move.b  #$06,$0033(a0)
		rts
loc_003234:
		move.w  $002A(a0),d0
		addq.w  #$0002,d0
		move.b  d0,$0033(a0)
		rts
