; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0004A4: 0004A4-000554 (confirmed: executed in the CDL runs)

sub_0004A4:
		bset.b  #$07,$0002(a0)
		beq.s   loc_000454
		btst.b  #$02,$0002(a0)
		bne.w   loc_00053A
		move.w  $0018(a0),d0
		subi.w  #$0070,d0
		cmpi.w  #$0160,d0
		bhi.w   sub_004120
		btst.b  #$04,$0002(a0)
		bne.s   loc_000526
		moveq.l #$24,d0
		jsr     sub_00023E(pc)
		move.l  $002A(a0),d1
		move.w  $0014(a0),d0
		cmp.w   $002E(a0),d0
		bls.s   loc_000504
		bset.b  #$07,$0025(a0)
		beq.s   loc_0004FE
		move.l  $001C(a0),d0
		asr.l   #$05,d0
		add.l   d0,$001C(a0)
		move.l  $002A(a0),d0
		asr.l   #$05,d0
		add.l   d0,$002A(a0)
loc_0004FE:
		sub.l   d1,$001C(a0)
		rts
loc_000504:
		bclr.b  #$07,$0025(a0)
		beq.s   loc_000520
		move.l  $001C(a0),d0
		asr.l   #$05,d0
		add.l   d0,$001C(a0)
		move.l  $002A(a0),d0
		asr.l   #$05,d0
		add.l   d0,$002A(a0)
loc_000520:
		add.l   d1,$001C(a0)
		rts
loc_000526:
		bset.b  #$02,$0002(a0)
		clr.l   $0020(a0)
		clr.l   $001C(a0)
		moveq.l #$28,d0
		jmp     sub_000234(pc)
loc_00053A:
		tst.b   $0010(a0)
		beq.w   sub_004120
		moveq.l #$28,d0
		jmp     sub_00023E(pc)
loc_000548:
		moveq.l #$B7,d7
		jsr     sub_004B1A(pc)
		moveq.l #$34,d0
		jsr     sub_000234(pc)
