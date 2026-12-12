; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B91E: 00B91E-00B948 (confirmed: executed in the CDL runs)

sub_00B91E:
		bset.b  #$07,($B141).w
		beq.w   loc_00BAD8
		btst.b  #$07,($B147).w
		bne.w   loc_00B9A8
		btst.b  #$07,($B145).w
		bne.s   loc_00B970
		moveq.l #$00,d0
		move.b  ($B152).w,d0
		jsr     sub_00B948(pc,d0.w)
		jmp     sub_00A81A(pc)
