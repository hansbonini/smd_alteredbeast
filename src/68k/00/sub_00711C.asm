; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00711C: 00711C-00718C (confirmed: executed in the CDL runs)

sub_00711C:
		move.w  #$0008,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
loc_00712E:
		move.w  #$FFE9,$002C(a0)
		move.l  #Anim_03F862,d1
		move.b  #$01,d2
		move.b  #$04,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$0C,$0011(a0)
		move.b  #$0C,$0012(a0)
		move.b  $002A(a0),$0001(a0)
		addq.w  #$0008,$000E(a0)
		move.l  #$FFFFC000,d1
		btst.b  #$02,$000F(a0)
		bne.s   loc_007174
		move.l  #$00004000,d1
loc_007174:
		move.l  d1,$0030(a0)
		cmpi.b  #$01,$0001(a0)
		beq.s   loc_00718A
		move.l  $0030(a0),$0020(a0)
		subq.w  #$0008,$000E(a0)
loc_00718A:
		rts
