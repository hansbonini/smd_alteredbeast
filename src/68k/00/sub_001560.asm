; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_001560: 001560-00159C (traced: reached by the static sweep)

sub_001560:
		add.w   d5,$0030(a0)
		andi.w  #$01FF,$0030(a0)
		move.w  $0030(a0),d7
		bsr.w   sub_0007AE
		muls.w  $0032(a0),d2
		lsr.l   #$08,d2
		muls.w  d2,d7
		lsr.l   #$08,d7
		add.w   $0036(a0),d7
		move.w  d7,$0014(a0)
		move.w  $0030(a0),d7
		bsr.w   sub_0007B2
		muls.w  $0032(a0),d7
		lsr.l   #$08,d7
		add.w   $0034(a0),d7
		move.w  d7,$0018(a0)
		rts
