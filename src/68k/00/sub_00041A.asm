; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00041A: 00041A-0004A4 (confirmed: executed in the CDL runs)

sub_00041A:
		bset.b  #$07,$0002(a0)
		beq.s   loc_000428
		moveq.l #$B7,d7
		jsr     sub_004B1A(pc)
loc_000428:
		cmpa.w  #$D080,a0
		beq.s   loc_000434
		move.b  #$40,$0013(a0)
loc_000434:
		btst.b  #$01,-$007E(a0)
		beq.w   sub_004120
		bsr.w   sub_000354
		tst.w   -$0064(a0)
		bmi.s   loc_00044E
		moveq.l #$30,d0
		jmp     sub_00023E(pc)
loc_00044E:
		moveq.l #$2C,d0
		jmp     sub_00023E(pc)
loc_000454:
		moveq.l #$B7,d7
		jsr     sub_004B1A(pc)
		cmpa.w  #$D080,a0
		beq.s   loc_000466
		move.b  #$40,$0013(a0)
loc_000466:
		moveq.l #$24,d0
		jsr     sub_000234(pc)
		move.l  #$00040000,$001C(a0)
		move.l  #$00008000,$002A(a0)
		bclr.b  #$07,$0025(a0)
		move.w  $0014(a0),$002E(a0)
		btst.b  #$00,$0025(a0)
		beq.s   loc_00049A
		move.l  #$FFFDE000,$0020(a0)
		rts
loc_00049A:
		move.l  #$00022000,$0020(a0)
		rts
