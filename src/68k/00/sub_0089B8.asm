; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0089B8: 0089B8-008AE2 (confirmed: executed in the CDL runs)

sub_0089B8:
		move.w  #$0008,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
loc_0089CA:
		move.l  #$00000000,$0020(a0)
		cmpi.w  #$0120,$0014(a0)
		bcs.s   loc_0089F2
		cmpi.w  #$0120,$0014(a1)
		bcc.s   loc_008A0A
		move.b  #$05,$0001(a0)
		move.l  #$FFF90000,$001C(a0)
		rts
loc_0089F2:
		cmpi.w  #$0120,$0014(a1)
		bcs.s   loc_008A0A
		move.b  #$06,$0001(a0)
		move.l  #$FFFE0000,$001C(a0)
		rts
loc_008A0A:
		move.w  #$000C,d2
		btst.l  #$07,d0
		beq.s   loc_008A18
		move.w  #$0010,d2
loc_008A18:
		move.w  d2,$000E(a0)
		move.b  #$10,$0034(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		move.b  #$02,$0001(a0)
		bset.b  #$01,$0002(a0)
		bsr.w   sub_00419A
		jsr     (sub_004CBA).l
		move.b  #$1C,$0000(a6)
		move.b  #$09,$0001(a6)
		bset.b  #$07,$0002(a6)
		bset.b  #$00,$0002(a6)
		move.l  #Anim_04005C,$000a(a6)
		move.b  #$02,$0011(a6)
		move.b  #$02,$0012(a6)
		move.l  $0014(a0),d2
		addi.l  #$FFD40000,d2
		move.l  d2,$0014(a6)
		move.l  #$FFD80000,d2
		move.w  #$001C,d3
		btst.b  #$02,$000F(a0)
		bne.s   loc_008A9A
		move.l  #$00280000,d2
		move.w  #$0020,d3
loc_008A9A:
		move.w  d3,$000E(a6)
		add.l   $0018(a0),d2
		move.l  d2,$0018(a6)
		move.l  a6,$0030(a0)
		rts
loc_008AAC:
		move.w  #$FFE1,$002C(a0)
		move.l  #Anim_04005C,d1
		move.b  #$01,d2
		move.b  #$06,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$01,$0001(a0)
		move.b  #$08,$0011(a0)
		move.b  #$08,$0012(a0)
		move.b  #$01,$0035(a0)
		rts
