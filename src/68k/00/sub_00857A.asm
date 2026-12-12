; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00857A: 00857A-008642 (confirmed: executed in the CDL runs)

sub_00857A:
		addi.l  #$00006000,$001C(a0)
		btst.b  #$07,$001D(a0)
		beq.s   loc_00858C
		rts
loc_00858C:
		bsr.w   sub_00642E
		beq.s   loc_008598
		cmpi.b  #$02,d0
		beq.s   loc_0085AA
loc_008598:
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcs.s   loc_0085AA
		rts
loc_0085AA:
		move.l  #$00000000,$001C(a0)
		andi.l  #$FFF00000,$0014(a0)
		move.b  #$01,$0001(a0)
		bra.w   loc_008654
loc_0085C4:
		subq.b  #$01,d0
		beq.s   loc_0085EA
		subq.b  #$01,d0
		beq.s   loc_008616
		move.b  #$00,$0001(a0)
		move.b  d1,$002A(a0)
		bsr.w   sub_008642
		btst.b  #$05,$0003(a1)
		bne.w   loc_0085E6
		rts
loc_0085E6:
		bra.w   loc_0064E4
loc_0085EA:
		move.l  #$FFFC0000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$05,$0001(a0)
		move.l  #$FFFE0000,d2
		tst.b   d1
		beq.s   loc_008610
		move.l  #$00020000,d2
loc_008610:
		move.l  d2,$0020(a0)
		rts
loc_008616:
		move.b  $0001(a0),$0031(a0)
		move.l  #$00000000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$04,$0001(a0)
		move.b  #$08,$0030(a0)
		moveq.l #$a7,d7
		jsr     (sub_004AF2).l
		rts
