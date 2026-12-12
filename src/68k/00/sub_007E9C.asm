; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007E9C: 007E9C-007EE4 (confirmed: executed in the CDL runs)

sub_007E9C:
		jsr     (sub_00224C).l
		bne.w   loc_008030
		addi.l  #$00004000,$001C(a0)
		btst.b  #$07,$001D(a0)
		beq.s   loc_007EB8
		rts
loc_007EB8:
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcs.s   loc_007ECA
		rts
loc_007ECA:
		move.b  #$10,$0031(a0)
		move.l  #$00000000,$001C(a0)
		andi.l  #$FFF00000,$0014(a0)
		bra.w   sub_00814C
