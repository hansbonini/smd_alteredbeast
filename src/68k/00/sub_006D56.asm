; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006D56: 006D56-006DE6 (confirmed: executed in the CDL runs)

sub_006D56:
		cmpi.b  #$05,$0001(a0)
		beq.s   loc_006D92
		bsr.w   sub_00642E
		cmpi.b  #$02,d0
		beq.s   loc_006D82
		move.w  #$0000,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcs.w   loc_006D82
		move.l  #$00040000,$001C(a0)
		rts
loc_006D82:
		move.l  #$00000000,$001C(a0)
		andi.l  #$FFF00000,$0014(a0)
loc_006D92:
		rts
loc_006D94:
		move.w  #$FFF5,$002C(a0)
		move.b  #$08,$0011(a0)
		move.b  #$08,$0012(a0)
		move.l  #Anim_03F566,d1
		move.b  #$01,d2
		move.b  #$04,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$01,$0001(a0)
		move.b  #$40,$0034(a0)
		move.l  #$FFFF8000,d2
		btst.b  #$02,$000F(a0)
		bne.s   loc_006DDC
		move.l  #$00008000,d2
loc_006DDC:
		move.l  d2,$0030(a0)
		move.l  d2,$0020(a0)
		rts
