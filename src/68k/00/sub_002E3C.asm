; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002E3C: 002E3C-002E64 (confirmed: executed in the CDL runs)

sub_002E3C:
		jsr     sub_003B46(pc)
		btst.b  #$07,$0025(a0)
		beq.w   sub_0030C6
		moveq.l #$44,d0
		jsr     sub_003CD8(pc)
		move.l  #$00018000,d0
		btst.b  #$00,$0025(a0)
		beq.w   sub_003D30
		bra.w   sub_003DB0
