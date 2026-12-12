; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006A9C: 006A9C-006AD2 (confirmed: executed in the CDL runs)

sub_006A9C:
		bsr.w   sub_00642E
		beq.s   loc_006AD0
		subq.b  #$01,d0
		bne.s   loc_006ACE
		tst.b   d5
		beq.s   loc_006ABE
		btst.b  #$02,$000F(a0)
		bne.s   loc_006AD0
		move.l  #$00000000,$0020(a0)
		bra.w   loc_006ACE
loc_006ABE:
		btst.b  #$02,$000F(a0)
		beq.s   loc_006AD0
		move.l  #$00000000,$0020(a0)
loc_006ACE:
		rts
loc_006AD0:
		rts
