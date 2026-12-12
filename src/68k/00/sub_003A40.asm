; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003A40: 003A40-003A6E (confirmed: executed in the CDL runs)

sub_003A40:
		move.l  #$00010000,d0
		cmpa.w  #$D000,a0
		beq.s   loc_003A52
		move.l  #$00014000,d0
loc_003A52:
		move.l  d0,$0020(a0)
		jsr     sub_003B46(pc)
		btst.b  #$07,$0025(a0)
		bne.s   loc_003A6C
		bclr.b  #$07,($B200).w
		bra.w   loc_0030CC
loc_003A6C:
		rts
