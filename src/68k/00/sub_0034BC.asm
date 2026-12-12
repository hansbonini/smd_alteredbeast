; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0034BC: 0034BC-003528 (confirmed: executed in the CDL runs)

sub_0034BC:
		bsr.w   sub_003C50
		tst.b   $0010(a0)
		bne.s   loc_0034F2
		bset.b  #$01,$0002(a0)
		bset.b  #$05,$0025(a0)
		bne.s   loc_0034DA
		moveq.l #$10,d0
		bsr.w   sub_003DD2
loc_0034DA:
		addq.b  #$01,$0012(a0)
		subq.b  #$01,$0032(a0)
		bne.s   loc_0034F2
		move.b  #$05,$0024(a0)
		jsr     sub_003C7C(pc)
		bra.w   sub_0033EA
loc_0034F2:
		jsr     sub_003B46(pc)
		btst.b  #$07,$0025(a0)
		beq.w   loc_0030CC
		move.w  ($B190).w,d0
		btst.l  #$0A,d0
		beq.s   loc_003512
		bset.b  #$00,$0025(a0)
		bra.s   loc_00351E
loc_003512:
		btst.l  #$0B,d0
		beq.s   loc_003522
		bclr.b  #$00,$0025(a0)
loc_00351E:
		jsr     sub_003D1C(pc)
loc_003522:
		moveq.l #$24,d0
		jmp     sub_003CA4(pc)
