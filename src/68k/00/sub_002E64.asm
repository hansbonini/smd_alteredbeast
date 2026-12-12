; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002E64: 002E64-002EBC (confirmed: executed in the CDL runs)

sub_002E64:
		moveq.l #$F0,d0
		move.w  ($B172).w,d1
		moveq.l #$10,d2
		moveq.l #$03,d3
		jsr     sub_003B50(pc)
		btst.b  #$07,$0025(a0)
		bne.s   loc_002E8E
		move.b  #$1E,$0032(a0)
		move.b  #$10,$0024(a0)
		move.w  #$00A7,d7
		jmp     sub_004B1A(pc)
loc_002E8E:
		move.l  #$00020000,d0
		btst.b  #$00,$0025(a0)
		bne.w   loc_002EA6
		jsr     sub_003D30(pc)
		bra.w   loc_002EAA
loc_002EA6:
		jsr     sub_003DB0(pc)
loc_002EAA:
		tst.w   $001C(a0)
		bmi.s   loc_002EB6
		moveq.l #$34,d0
		jmp     sub_003CD8(pc)
loc_002EB6:
		moveq.l #$30,d0
		jmp     sub_003CD8(pc)
