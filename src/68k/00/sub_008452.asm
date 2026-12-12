; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008452: 008452-0084FC (confirmed: executed in the CDL runs)

sub_008452:
		bsr.w   sub_00419A
		jsr     (sub_00224C).l
		bne.w   loc_0085C4
		bsr.w   sub_00642E
		beq.s   loc_00849C
		cmpi.b  #$02,d0
		beq.s   loc_0084C4
		btst.b  #$02,$000F(a0)
		beq.s   loc_008488
		tst.b   d5
		bne.s   loc_00849C
		move.b  $0024(a0),$0024(a1)
		move.b  #$01,$002B(a1)
		bra.w   loc_0084D0
loc_008488:
		tst.b   d5
		beq.s   loc_00849C
		move.b  $0024(a0),$0024(a1)
		move.b  #$01,$002B(a1)
		bra.w   loc_0084D0
loc_00849C:
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcs.s   loc_0084C4
		move.l  #$00000000,$0020(a0)
		move.l  #$00020000,$001C(a0)
		move.b  #$03,$0001(a0)
		rts
loc_0084C4:
		move.w  #$0050,d1
		bsr.w   sub_00637C
		beq.w   loc_008654
loc_0084D0:
		addq.w  #$0008,$000E(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$02,$0001(a0)
		move.b  #$04,$0011(a0)
		move.b  #$04,$0012(a0)
		move.b  #$00,$0010(a0)
		bset.b  #$01,$0002(a0)
		rts
