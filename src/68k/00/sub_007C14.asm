; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007C14: 007C14-007D28 (confirmed: executed in the CDL runs)

sub_007C14:
		subq.b  #$01,$0034(a0)
		beq.s   loc_007C1C
		rts
loc_007C1C:
		move.l  #$FFFE8000,d2
		move.w  #$0004,d3
		btst.b  #$02,$000F(a0)
		bne.s   loc_007C38
		move.l  #$00018000,d2
		move.w  #$0008,d3
loc_007C38:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		move.l  #$FFFC0000,$001C(a0)
		move.b  #$01,$0001(a0)
		bra.w   sub_00419A
loc_007C52:
		subq.b  #$01,d0
		beq.s   loc_007C76
		subq.b  #$01,d0
		beq.s   loc_007CA8
		move.b  #$00,$0001(a0)
		move.b  d1,$002A(a0)
		move.w  #$0004,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
loc_007C76:
		move.l  #$FFFE8000,d2
		move.w  #$0008,d3
		tst.b   d1
		beq.s   loc_007C8E
		move.l  #$00018000,d2
		move.w  #$0004,d3
loc_007C8E:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		move.l  #$FFFC0000,$001C(a0)
		move.b  #$04,$0001(a0)
		bra.w   sub_00419A
loc_007CA8:
		move.l  #$00000000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		move.w  #$0018,d3
		tst.b   d1
		beq.s   loc_007CC4
		move.w  #$0014,d3
loc_007CC4:
		move.w  d3,$000E(a0)
		move.b  #$05,$0001(a0)
		move.b  #$18,$0034(a0)
		jsr     (sub_00419A).l
		moveq.l #$a7,d7
		jsr     (sub_004AF2).l
		rts
loc_007CE4:
		bset.b  #$00,$0002(a0)
		move.l  #Anim_03FAD4,d1
		move.b  #$02,d2
		move.b  #$04,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$01,$0001(a0)
		move.l  #$FFFE8000,d1
		btst.b  #$02,$000F(a0)
		bne.s   loc_007D1A
		move.l  #$00018000,d1
loc_007D1A:
		move.l  d1,$0020(a0)
		move.l  #$FFFC0000,$001C(a0)
		rts
