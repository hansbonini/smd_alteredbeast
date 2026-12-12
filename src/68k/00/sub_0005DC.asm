; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0005DC: 0005DC-00063A (confirmed: executed in the CDL runs)

sub_0005DC:
		bset.b  #$07,$0002(a0)
		beq.s   loc_0005A8
		btst.b  #$02,$0002(a0)
		bne.s   loc_00062C
		move.w  $0018(a0),d0
		subi.w  #$0060,d0
		cmpi.w  #$0180,d0
		bhi.w   sub_004120
		btst.b  #$04,$0002(a0)
		bne.s   loc_000616
		tst.b   $0010(a0)
		beq.s   loc_000610
		moveq.l #$38,d0
		jmp     sub_00023E(pc)
loc_000610:
		moveq.l #$44,d0
		jmp     sub_00023E(pc)
loc_000616:
		bset.b  #$02,$0002(a0)
		move.b  #$14,$0032(a0)
		clr.l   $0020(a0)
		moveq.l #$3C,d0
		jmp     sub_000234(pc)
loc_00062C:
		subq.b  #$01,$0032(a0)
		beq.w   sub_004120
		moveq.l #$3C,d0
		jmp     sub_00023E(pc)
