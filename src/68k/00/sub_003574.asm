; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003574: 003574-003656 (confirmed: executed in the CDL runs)

sub_003574:
		jsr     sub_003BB6(pc)
		bcc.w   loc_003314
		bclr.b  #$03,$0003(a0)
		beq.s   loc_00358E
		cmpi.w  #$0003,$002A(a0)
		bcs.w   loc_0036C2
loc_00358E:
		jsr     sub_003BB6(pc)
		bcc.w   loc_003314
		move.w  ($B190).w,d0
		btst.l  #$06,d0
		bne.s   loc_0035D6
		btst.l  #$04,d0
		bne.s   loc_0035F6
		btst.l  #$05,d0
		bne.w   loc_0032FA
		btst.l  #$09,d0
		beq.w   loc_0030CC
		btst.l  #$0A,d0
		beq.s   loc_0035C4
		bset.b  #$00,$0025(a0)
		bra.s   loc_0035D0
loc_0035C4:
		btst.l  #$0B,d0
		beq.s   loc_0035D0
		bclr.b  #$00,$0025(a0)
loc_0035D0:
		moveq.l #$14,d0
		jmp     sub_003CD8(pc)
loc_0035D6:
		bsr.w   sub_003C50
		bclr.b  #$05,$0025(a0)
		move.b  #$0A,$0032(a0)
		move.b  #$09,$0024(a0)
		moveq.l #$18,d0
		jsr     sub_003C9A(pc)
		bra.w   loc_00321C
loc_0035F6:
		bsr.w   sub_003C50
		bclr.b  #$05,$0025(a0)
		moveq.l #$1C,d0
		jsr     sub_003C9A(pc)
		move.w  $002A(a0),d0
		cmpi.w  #$0003,d0
		bcs.s   loc_003638
		moveq.l #$28,d0
		bsr.w   sub_003DD2
		bset.b  #$01,$0002(a0)
		move.w  $002A(a0),d0
		cmpi.w  #$0003,d0
		beq.w   loc_00329A
		cmpi.w  #$0005,d0
		bcs.w   loc_0032A8
		beq.w   loc_0032C4
		bra.w   loc_003278
loc_003638:
		moveq.l #$AD,d7
		jsr     sub_004B1A(pc)
		move.w  $002A(a0),d0
		addq.w  #$0002,d0
		move.b  d0,$0033(a0)
		move.b  #$0B,$0032(a0)
		move.b  #$0A,$0024(a0)
		rts
