; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00075A: 00075A-0007AE (confirmed: executed in the CDL runs)

sub_00075A:
		btst.b  #$07,$0021(a0)
		bne.s   loc_00076C
		cmpi.w  #$01B0,$0018(a0)
		bcc.s   loc_000774
		bra.s   loc_000778
loc_00076C:
		cmpi.w  #$0090,$0018(a0)
		bcc.s   loc_000778
loc_000774:
		neg.l   $0020(a0)
loc_000778:
		rts
loc_00077A:
		add.w   d5,$0030(a0)
		andi.w  #$01FF,$0030(a0)
		move.w  $0030(a0),d7
		bsr.s   sub_0007AE
		muls.w  $0032(a0),d7
		lsr.l   #$08,d7
		add.w   $0036(a0),d7
		move.w  d7,$0014(a0)
		move.w  $0030(a0),d7
		bsr.s   sub_0007B2
		muls.w  $0032(a0),d7
		lsr.l   #$08,d7
		add.w   $0034(a0),d7
		move.w  d7,$0018(a0)
		rts
