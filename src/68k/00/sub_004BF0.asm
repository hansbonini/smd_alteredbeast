; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004BF0: 004BF0-004C02 (confirmed: executed in the CDL runs)

sub_004BF0:
		moveq.l #$00,d5
loc_004BF2:
		move.b  (a6),d4
		asr.w   #$04,d4
		bsr.s   sub_004C02
		move.b  (a6)+,d4
		bsr.s   sub_004C02
		dbf     d6,loc_004BF2
		rts
