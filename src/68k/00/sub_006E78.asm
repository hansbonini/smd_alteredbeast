; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006E78: 006E78-006F44 (confirmed: executed in the CDL runs)

sub_006E78:
		tst.b   $0001(a0)
		beq.s   loc_006ECE
		bsr.w   sub_00642E
		beq.s   loc_006E94
		subq.b  #$01,d0
		bne.s   loc_006EBE
		tst.b   $0031(a0)
		beq.s   loc_006ED0
		move.b  #$00,$0031(a0)
loc_006E94:
		move.w  #$FFF4,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcs.w   loc_006EBE
		move.w  #$000C,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcs.w   loc_006EBE
		move.l  #$00040000,$001C(a0)
		rts
loc_006EBE:
		move.l  #$00000000,$001C(a0)
		andi.l  #$FFF00000,$0014(a0)
loc_006ECE:
		rts
loc_006ED0:
		neg.l   $0020(a0)
		move.w  #$0004,d2
		btst.b  #$07,$0021(a0)
		bne.s   loc_006EE4
		move.w  #$0008,d2
loc_006EE4:
		move.w  d2,$000E(a0)
		move.b  #$01,$0031(a0)
		rts
loc_006EF0:
		move.w  #$FFF6,$002C(a0)
		move.l  #Anim_03F78A,d1
		move.b  #$02,d2
		move.b  #$02,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$04,$0011(a0)
		move.b  #$04,$0012(a0)
		bset.b  #$01,$0002(a0)
		move.b  #$08,$0030(a0)
		move.b  #$01,$0001(a0)
		move.l  #$FFFE0000,d1
		btst.b  #$02,$000F(a0)
		bne.s   loc_006F3E
		move.l  #$00020000,d1
loc_006F3E:
		move.l  d1,$0020(a0)
		rts
