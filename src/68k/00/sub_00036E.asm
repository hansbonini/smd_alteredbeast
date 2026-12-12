; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00036E: 00036E-0003CE (confirmed: executed in the CDL runs)

sub_00036E:
		btst.b  #$01,-$007E(a0)
		beq.w   sub_004120
		bset.b  #$07,$0002(a0)
		bne.s   loc_000386
		moveq.l #$B7,d7
		jsr     sub_004B1A(pc)
loc_000386:
		cmpa.w  #$D080,a0
		beq.s   loc_000392
		move.b  #$40,$0013(a0)
loc_000392:
		bsr.s   sub_000354
		moveq.l #$20,d0
		jmp     sub_00023E(pc)
loc_00039A:
		moveq.l #$B7,d7
		jsr     sub_004B1A(pc)
		cmpa.w  #$D080,a0
		beq.s   loc_0003AC
		move.b  #$40,$0013(a0)
loc_0003AC:
		moveq.l #$18,d0
		jsr     sub_00023E(pc)
		btst.b  #$00,$0025(a0)
		beq.s   loc_0003C4
		move.l  #$FFFA0000,$0020(a0)
		rts
loc_0003C4:
		move.l  #$00060000,$0020(a0)
		rts
