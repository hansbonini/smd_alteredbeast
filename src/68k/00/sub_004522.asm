; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004522: 004522-00456E (confirmed: executed in the CDL runs)

sub_004522:
		move.l  a6,d5
		lea     ($00C00004).l,a5
		move.l  #$00940000,d4
		move.w  d6,d4
		lsl.l   #$08,d4
		move.w  #$9300,d4
		move.b  d6,d4
		move.l  d4,(a5)
		lsr.w   #$01,d5
		andi.l  #$007FFFFF,d5
		move.l  #$00960000,d4
		move.w  d5,d4
		lsl.l   #$08,d4
		move.w  #$9500,d4
		move.b  d5,d4
		move.l  d4,(a5)
		swap    d5
		move.w  #$9700,d4
		move.b  d5,d4
		move.w  d4,(a5)
		ori.w   #$0080,d7
		swap    d7
		move.w  d7,(a5)
		swap    d7
		move.w  d7,(a5)
		rts
