; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_009758: 009758-0097C8 (confirmed: executed in the CDL runs)

sub_009758:
		bset.b  #$07,($B141).w
		beq.w   loc_009836
		btst.b  #$07,($B145).w
		bne.s   loc_0097A2
		btst.b  #$07,($B147).w
		bne.s   loc_0097A2
		move.w  #$BA80,($B156).w
		movea.w ($B176).w,a0
		tst.b   (a0)
		beq.s   loc_009790
		jsr     sub_0099E0(pc)
		tst.b   (a0)
		beq.s   loc_009790
		bsr.w   sub_0041D2
		bsr.w   sub_00426C
loc_009790:
		bsr.w   sub_0097FC
		bsr.s   sub_0097C8
		btst.b  #$03,($B618).w
		bne.s   loc_0097A8
		jmp     sub_00A81A(pc)
loc_0097A2:
		move.w  #$0008,d0
		bra.s   loc_0097AC
loc_0097A8:
		move.w  #$0004,d0
loc_0097AC:
		move.w  d0,($B140).w
		move.l  #$00000000,($B616).w
		move.l  #$00000000,($B61A).w
		lea     ($E340).w,a0
		bra.w   sub_004120
