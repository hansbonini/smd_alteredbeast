; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00057E: 00057E-0005DC (confirmed: executed in the CDL runs)

sub_00057E:
		bset.b  #$07,$0002(a0)
		beq.s   loc_00058C
		moveq.l #$B3,d7
		jsr     sub_004B1A(pc)
loc_00058C:
		cmpa.w  #$D080,a0
		beq.s   loc_000598
		move.b  #$40,$0013(a0)
loc_000598:
		btst.b  #$01,-$007E(a0)
		beq.w   sub_004120
		moveq.l #$40,d0
		jmp     sub_00023E(pc)
loc_0005A8:
		moveq.l #$B3,d7
		jsr     sub_004B1A(pc)
		cmpa.w  #$D080,a0
		beq.s   loc_0005BA
		move.b  #$40,$0013(a0)
loc_0005BA:
		moveq.l #$38,d0
		jsr     sub_000234(pc)
		btst.b  #$00,$0025(a0)
		beq.s   loc_0005D2
		move.l  #$FFFA0000,$0020(a0)
		rts
loc_0005D2:
		move.l  #$00060000,$0020(a0)
		rts
