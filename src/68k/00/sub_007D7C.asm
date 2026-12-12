; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007D7C: 007D7C-007DD8 (confirmed: executed in the CDL runs)

sub_007D7C:
		jsr     (sub_00224C).l
		bne.w   loc_008030
		bsr.w   sub_00419A
		bsr.w   sub_008000
		tst.b   $0031(a0)
		beq.s   loc_007D9A
		subq.b  #$01,$0031(a0)
		bra.s   loc_007DA6
loc_007D9A:
		move.w  #$0060,d1
		bsr.w   sub_00637C
		bne.w   loc_007FA4
loc_007DA6:
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcc.s   loc_007DB8
		rts
loc_007DB8:
		move.l  #$00000000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$00,$0010(a0)
		move.b  #$05,$0001(a0)
		bra.w   sub_00419A
