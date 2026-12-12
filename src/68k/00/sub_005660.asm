; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005660: 005660-005718 (confirmed: executed in the CDL runs)

sub_005660:
		move.b  $0010(a0),d1
		bne.s   loc_00566C
		bsr.w   sub_00224C
		bne.s   loc_00566E
loc_00566C:
		rts
loc_00566E:
		move.l  #$FFFE0000,d4
		move.b  #$01,d3
		move.w  #$FF98,d5
		btst.b  #$02,$000F(a0)
		bne.w   loc_005694
		move.b  #$02,d3
		move.w  #$0068,d5
		jmp     (loc_005694).l
loc_005694:
		subq.b  #$01,d0
		bne.s   loc_00569A
		rts
loc_00569A:
		bsr.w   sub_004CBA
		bset.b  #$07,$0002(a6)
		move.b  #$12,$0000(a6)
		move.w  $0018(a0),$0018(a6)
		move.w  $0014(a0),$0014(a6)
		add.w   d5,$0014(a6)
		move.w  #$0000,$000E(a6)
		move.l  #Anim_03F454,$000a(a6)
		move.b  d3,$0010(a6)
		move.l  d4,$001C(a6)
		move.l  #$FFFE0000,d2
		move.b  d1,d1
		beq.s   loc_0056E0
		move.l  #$00020000,d2
loc_0056E0:
		move.l  d2,$0020(a6)
		move.b  #$00,$0001(a6)
		moveq.l #$B6,d7
		jsr     (sub_004AF2).l
		bsr.s   sub_005718
		bsr.w   sub_0062BC
		cmpi.b  #$03,$0001(a0)
		beq.w   sub_004120
		bclr.b  #$01,$0002(a0)
		move.b  #$01,$0010(a0)
		move.b  #$02,$0012(a0)
		bra.w   sub_00419A
