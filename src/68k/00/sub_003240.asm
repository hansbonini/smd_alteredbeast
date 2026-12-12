; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003240: 003240-003354 (confirmed: executed in the CDL runs)

sub_003240:
		bclr.b  #$00,$0025(a0)
loc_003246:
		bsr.w   sub_003C50
		moveq.l #$10,d0
		jsr     sub_003C9A(pc)
		move.w  $002A(a0),d0
		cmpi.w  #$0003,d0
		bcs.s   loc_003286
		moveq.l #$08,d0
		bsr.w   sub_003DD2
		bset.b  #$01,$0002(a0)
		move.w  $002A(a0),d0
		cmpi.w  #$0003,d0
		beq.s   loc_00329A
		cmpi.w  #$0005,d0
		bcs.s   loc_0032A8
		beq.s   loc_0032C4
loc_003278:
		move.b  #$14,$0032(a0)
		move.b  #$15,$0024(a0)
		rts
loc_003286:
		moveq.l #$AD,d7
		jsr     sub_004B1A(pc)
		move.b  #$0B,$0032(a0)
		move.b  #$03,$0024(a0)
		rts
loc_00329A:
		move.b  #$14,$0032(a0)
		move.b  #$14,$0024(a0)
		rts
loc_0032A8:
		move.b  #$12,$0032(a0)
		move.b  #$17,$0024(a0)
		bset.b  #$07,$0025(a0)
		move.l  #$FFFA0000,$001C(a0)
		rts
loc_0032C4:
		move.l  #$FFFA0000,$001C(a0)
		bset.b  #$07,$0025(a0)
loc_0032D2:
		move.b  #$16,$0024(a0)
		move.b  #$06,$0033(a0)
		moveq.l #$B7,d7
		jmp     sub_004B1A(pc)
loc_0032E4:
		jsr     sub_003C7C(pc)
		move.b  #$08,$0024(a0)
		bclr.b  #$01,$0002(a0)
		moveq.l #$14,d0
		jmp     sub_003CD8(pc)
loc_0032FA:
		btst.l  #$08,d0
		beq.s   loc_00330C
		move.b  #$04,$0024(a0)
		moveq.l #$40,d0
		jmp     sub_003C9A(pc)
loc_00330C:
		move.l  #$FFFBC000,$001C(a0)
loc_003314:
		clr.w   $0038(a0)
		bclr.b  #$01,$0002(a0)
		bclr.b  #$05,$0025(a0)
		move.b  #$05,$0024(a0)
		bset.b  #$07,$0025(a0)
		btst.l  #$0A,d0
		beq.s   loc_00333E
		bset.b  #$00,$0025(a0)
		bra.s   loc_00334A
loc_00333E:
		btst.l  #$0B,d0
		beq.s   loc_00334E
		bclr.b  #$00,$0025(a0)
loc_00334A:
		bsr.w   sub_003D1C
loc_00334E:
		moveq.l #$20,d0
		jmp     sub_003CD8(pc)
