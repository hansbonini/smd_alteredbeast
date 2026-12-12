; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006B94: 006B94-006D1E (confirmed: executed in the CDL runs)

sub_006B94:
		subq.b  #$01,$0034(a0)
		beq.w   loc_006B9E
		rts
loc_006B9E:
		move.w  #$0000,d1
		bsr.w   sub_0062DA
		beq.s   loc_006BBE
		move.l  #$FFFF8000,d2
		btst.l  #$07,d0
		beq.s   loc_006BBA
		move.l  #$00008000,d2
loc_006BBA:
		move.l  d2,$0030(a0)
loc_006BBE:
		move.l  $0030(a0),$0020(a0)
		move.w  #$0004,d2
		btst.b  #$07,$0021(a0)
		bne.s   loc_006BD4
		move.w  #$0008,d2
loc_006BD4:
		move.w  d2,$000E(a0)
		move.b  #$08,$0011(a0)
		move.b  #$08,$0012(a0)
		move.b  #$00,$0010(a0)
		move.b  #$40,$0034(a0)
		move.b  #$01,$0001(a0)
		bclr.b  #$01,$0002(a0)
		move.l  #$00000000,$001C(a0)
		bsr.w   sub_006A9C
		rts
loc_006C0A:
		move.b  #$00,$0010(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$18,$0034(a0)
		move.b  #$02,$0001(a0)
		rts
loc_006C26:
		move.w  #$000C,d2
		btst.l  #$07,d0
		beq.s   loc_006C34
		move.w  #$0010,d2
loc_006C34:
		move.w  d2,$000E(a0)
		move.b  #$0C,$0011(a0)
		move.b  #$0C,$0012(a0)
		move.b  #$00,$0010(a0)
		move.l  #$00000000,$0020(a0)
		move.b  $002A(a0),$0034(a0)
		move.b  #$03,$0001(a0)
		bset.b  #$01,$0002(a0)
		rts
loc_006C66:
		move.l  #$00008000,d2
		move.w  #$0004,d3
		btst.b  #$02,$000F(a0)
		bne.s   loc_006C82
		move.l  #$FFFF8000,d2
		move.w  #$0008,d3
loc_006C82:
		move.w  d3,$000E(a0)
		move.l  d2,$0020(a0)
		move.b  #$08,$0011(a0)
		move.b  #$08,$0012(a0)
		move.b  #$00,$0010(a0)
		move.b  #$30,$0034(a0)
		move.b  #$04,$0001(a0)
		bclr.b  #$01,$0002(a0)
		rts
loc_006CB0:
		subq.b  #$01,d0
		beq.s   loc_006CDA
		subq.b  #$01,d0
		beq.s   loc_006CF8
		move.b  #$00,$0001(a0)
		move.b  #$00,$002E(a0)
		move.b  d1,$002A(a0)
		move.w  #$0002,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
loc_006CDA:
		bsr.w   sub_006D1E
		move.b  #$05,$0001(a0)
		move.b  #$11,$0034(a0)
		move.l  #$FFFC0000,$001C(a0)
		jmp     (sub_00419A).l
loc_006CF8:
		bsr.w   sub_006D1E
		move.l  #$00000000,$0020(a0)
		move.b  #$06,$0001(a0)
		move.b  #$18,$0034(a0)
		moveq.l #$a7,d7
		jsr     (sub_004AF2).l
		jmp     (sub_00419A).l
