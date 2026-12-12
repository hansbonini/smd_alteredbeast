; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0050BA: 0050BA-005130 (confirmed: executed in the CDL runs)

sub_0050BA:
		bsr.w   sub_005132
		subq.b  #$01,$0030(a0)
		bne.w   sub_00419A
		move.b  #$31,$0030(a0)
		move.b  #$00,$0010(a0)
		bsr.w   sub_00419A
		move.b  #$03,$0001(a0)
		tst.b   $0033(a0)
		bne.s   loc_0050F2
		tst.b   $002A(a0)
		bne.s   loc_0050FA
		move.b  $0024(a0),d1
		sub.b   d1,$0025(a0)
		bcs.s   loc_0050FA
loc_0050F2:
		move.b  #$00,$0033(a0)
		rts
loc_0050FA:
		tst.b   $002A(a0)
		beq.w   loc_008244
		cmpi.b  #$02,$002A(a0)
		beq.w   loc_008244
		jsr     (sub_004CBA).l
		move.b  #$10,$0000(a6)
		move.l  $0018(a0),$0018(a6)
		move.l  $0014(a0),$0014(a6)
		addi.l  #$00500000,$0014(a6)
		bra.w   loc_008244
