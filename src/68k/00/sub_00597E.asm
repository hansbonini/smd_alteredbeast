; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00597E: 00597E-005B22 (confirmed: executed in the CDL runs)

sub_00597E:
		movea.l $0030(a0),a1
		btst.b  #$04,$0002(a1)
		bne.w   loc_005A00
		subq.b  #$01,$0038(a0)
		bne.s   loc_0059BC
		bset.b  #$01,$0002(a0)
		jsr     (sub_00224C).l
		movea.l $0030(a0),a1
		move.b  #$20,$0038(a0)
		btst.b  #$03,$0002(a1)
		bne.s   loc_0059BC
		bclr.b  #$06,$0002(a1)
		bclr.b  #$04,$0002(a1)
loc_0059BC:
		cmpi.w  #$0006,$002A(a1)
		beq.s   loc_005A0E
		move.w  $0014(a1),d2
		subi.w  #$0034,d2
		move.w  d2,$0014(a0)
		move.l  $0018(a1),$0018(a0)
		move.b  #$02,$0012(a0)
		move.w  #$001C,d2
		btst.b  #$00,$0025(a1)
		beq.s   loc_0059EC
		move.w  #$0020,d2
loc_0059EC:
		cmp.w   $000E(a0),d2
		beq.w   sub_00419A
		move.w  d2,$000E(a0)
		subq.b  #$01,$0037(a0)
		bne.w   sub_00419A
loc_005A00:
		bclr.b  #$07,$0003(a1)
		move.b  #$03,d0
		bra.w   loc_005AC2
loc_005A0E:
		move.l  $0014(a1),d2
		addi.l  #$FFE80000,d2
		move.l  d2,$0014(a0)
		move.b  #$02,$0012(a0)
		move.l  #$00280000,d3
		move.w  #$001C,d4
		btst.b  #$00,$0025(a1)
		beq.s   loc_005A3E
		move.l  #$FFD80000,d3
		move.w  #$0020,d4
loc_005A3E:
		move.l  $0018(a1),d2
		add.l   d3,d2
		move.l  d2,$0018(a0)
		cmp.w   $000E(a0),d4
		beq.w   sub_00419A
		move.w  d4,$000E(a0)
		subq.b  #$01,$0037(a0)
		bne.w   sub_00419A
		bclr.b  #$07,$0003(a1)
		move.b  #$03,d0
		bra.w   loc_005AC2
loc_005A6A:
		move.l  #$00000000,$0020(a0)
		move.l  #$00020000,$001C(a0)
		move.b  #$07,$0001(a0)
		rts
loc_005A82:
		move.b  #$06,$0001(a0)
		move.l  #$FFFF0000,d2
		move.w  #$000C,d3
		btst.l  #$07,d0
		beq.s   loc_005AA2
		move.l  #$00010000,d2
		move.w  #$0010,d3
loc_005AA2:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		move.l  #$FFF60000,$001C(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		bra.w   sub_00419A
loc_005AC2:
		btst.b  #$07,$0003(a1)
		bne.w   loc_005B3E
		subq.b  #$01,d0
		beq.w   loc_005B34
		subq.b  #$01,d0
		beq.w   loc_005B4A
		addi.l  #$FFFC0000,$001C(a0)
		move.l  #$00000000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$00,$0001(a0)
		move.b  #$06,$0036(a0)
		move.w  #$0000,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		bsr.w   sub_005B22
		jsr     (sub_00419A).l
		moveq.l #$A8,d7
		jsr     (sub_004AF2).l
		rts
