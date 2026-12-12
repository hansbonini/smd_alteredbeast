; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002EBC: 002EBC-002EEE (confirmed: executed in the CDL runs)

sub_002EBC:
		moveq.l #$F0,d0
		move.w  ($B172).w,d1
		moveq.l #$10,d2
		moveq.l #$03,d3
		jsr     sub_003B50(pc)
		btst.b  #$07,$0025(a0)
		beq.w   sub_0030C6
		moveq.l #$44,d0
		jsr     sub_003CD8(pc)
		move.l  #$00020000,d0
		btst.b  #$00,$0025(a0)
		bne.w   sub_003DB0
		bra.w   sub_003D30
