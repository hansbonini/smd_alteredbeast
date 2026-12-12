; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00A942: 00A942-00A9B2 (confirmed: executed in the CDL runs)

sub_00A942:
		bset.b  #$07,$0002(a0)
		bne.s   loc_00A970
		move.w  #$00FD,$0018(a0)
		move.w  #$0060,$0014(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_07F4A2,$0006(a0)
		move.w  #$0078,$0032(a0)
		move.b  #$a0,$0013(a0)
loc_00A970:
		btst.b  #$07,($B145).w
		bne.s   loc_00A98E
		btst.b  #$07,($B147).w
		bne.s   loc_00A98E
		btst.b  #$00,$0025(a0)
		beq.s   loc_00A998
		subq.w  #$0001,$0032(a0)
		bne.s   loc_00A9B0
loc_00A98E:
		move.b  #$00,($B140).w
		jmp     sub_004120(pc)
loc_00A998:
		subq.w  #$0001,$0032(a0)
		bne.s   loc_00A9B0
		move.w  #$00D0,$0014(a0)
		bset.b  #$00,$0025(a0)
		move.w  #$08E8,$0032(a0)
loc_00A9B0:
		rts
