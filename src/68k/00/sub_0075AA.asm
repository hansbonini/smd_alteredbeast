; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0075AA: 0075AA-007614 (confirmed: executed in the CDL runs)

sub_0075AA:
		bsr.w   sub_00419A
		bsr.w   sub_00623A
		bsr.w   sub_00224C
		bne.w   loc_0076D2
		tst.b   $0036(a0)
		beq.s   loc_0075C6
		subq.b  #$01,$0036(a0)
		rts
loc_0075C6:
		move.w  #$0018,d1
		bsr.w   sub_00637C
		bne.s   loc_0075D2
		rts
loc_0075D2:
		move.b  #$02,$0001(a0)
		bset.b  #$01,$0002(a0)
		move.l  #$00030000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		addq.w  #$0008,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		move.w  $0014(a1),d1
		addi.w  #$FFE0,d1
		move.w  d1,$0038(a0)
		move.b  #$20,$0036(a0)
		bra.w   sub_00419A
