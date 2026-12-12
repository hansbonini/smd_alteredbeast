; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005916: 005916-00597E (confirmed: executed in the CDL runs)

sub_005916:
		addi.l  #$00006000,$001C(a0)
		btst.b  #$07,$001D(a0)
		beq.s   loc_005928
		rts
loc_005928:
		bsr.w   sub_00642E
		beq.s   loc_00593A
		subq.b  #$01,d0
		bne.s   loc_00594A
		move.l  #$00000000,$0020(a0)
loc_00593A:
		move.w  #$0000,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcs.s   loc_00594A
		rts
loc_00594A:
		andi.l  #$FFF00000,$0014(a0)
		move.b  #$03,$0001(a0)
		move.l  #$00000000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		subi.w  #$0010,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		bra.w   sub_00419A
