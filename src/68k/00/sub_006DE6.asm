; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006DE6: 006DE6-006E66 (confirmed: executed in the CDL runs)

sub_006DE6:
		bset.b  #$07,$0002(a0)
		beq.w   loc_006EF0
		tst.b   $0001(a0)
		bne.w   loc_006E0C
		cmpi.b  #$01,$0010(a0)
		bne.w   sub_00419A
		subq.b  #$01,$0030(a0)
		beq.w   sub_004120
		rts
loc_006E0C:
		bsr.w   sub_00419A
		bsr.w   sub_006E78
		bsr.w   sub_00224C
		bne.s   loc_006E1C
		rts
loc_006E1C:
		cmpi.b  #$03,d0
		beq.s   loc_006E24
		rts
loc_006E24:
		bsr.s   sub_006E66
		addq.w  #$0008,$000E(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$00,$0010(a0)
		move.b  #$00,$0001(a0)
		move.b  #$04,$0011(a0)
		move.b  #$04,$0012(a0)
		btst.b  #$05,$0003(a1)
		bne.w   loc_006E62
		moveq.l #$B6,d7
		jsr     (sub_004AF2).l
		bsr.w   sub_0062BC
		rts
loc_006E62:
		bra.w   loc_0064E4
