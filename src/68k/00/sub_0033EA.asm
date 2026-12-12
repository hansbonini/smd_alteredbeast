; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0033EA: 0033EA-0034BC (confirmed: executed in the CDL runs)

sub_0033EA:
		bclr.b  #$01,$0002(a0)
		jsr     sub_003B46(pc)
		btst.b  #$07,$0025(a0)
		beq.w   loc_0030CC
		move.w  ($B190).w,d0
		btst.l  #$04,d0
		bne.w   loc_003452
loc_00340A:
		btst.l  #$06,d0
		bne.w   loc_003436
		btst.l  #$0A,d0
		beq.s   loc_003420
		bset.b  #$00,$0025(a0)
		bra.s   loc_00342C
loc_003420:
		btst.l  #$0B,d0
		beq.s   loc_003430
		bclr.b  #$00,$0025(a0)
loc_00342C:
		jsr     sub_003D1C(pc)
loc_003430:
		moveq.l #$20,d0
		jmp     sub_003CD8(pc)
loc_003436:
		bclr.b  #$05,$0025(a0)
		move.b  #$08,$0032(a0)
		move.b  #$06,$0024(a0)
		moveq.l #$24,d0
		jsr     sub_003C9A(pc)
		bra.w   loc_00321C
loc_003452:
		bsr.w   sub_003C50
		bset.b  #$01,$0002(a0)
		moveq.l #$28,d0
		jsr     sub_003CD8(pc)
		moveq.l #$18,d0
		bsr.w   sub_003DD2
		move.w  $002A(a0),d0
		cmpi.w  #$0003,d0
		bcs.s   loc_003486
		beq.w   loc_0034A4
		cmpi.w  #$0005,d0
		bcs.w   loc_0032A8
		beq.w   loc_0032D2
		bra.w   loc_003278
loc_003486:
		moveq.l #$AD,d7
		jsr     sub_004B1A(pc)
		move.w  $002A(a0),d0
		addq.w  #$0002,d0
		move.b  d0,$0033(a0)
		move.b  #$08,$0032(a0)
		move.b  #$07,$0024(a0)
		rts
loc_0034A4:
		bset.b  #$06,$0025(a0)
		beq.w   loc_00329A
		move.w  ($B190).w,d0
		bclr.b  #$01,$0002(a0)
		bra.w   loc_00340A
