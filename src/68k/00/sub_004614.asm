; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004614: 004614-004656 (confirmed: executed in the CDL runs)

sub_004614:
		moveq.l #$00,d5
		move.w  #$8F01,($00C00004).l
		lea     ($00C00004).l,a5
		move.l  #$00940000,d4
		move.w  d6,d4
		lsl.l   #$08,d4
		move.w  #$9300,d4
		move.b  d6,d4
		move.l  d4,(a5)
		move.w  #$9780,(a5)
		ori.l   #$40000080,d7
		move.l  d7,(a5)
		move.b  d5,($00C00000).l
loc_004648:
		move.w  (a5),d4
		btst.l  #$01,d4
		bne.s   loc_004648
		move.w  #$8F02,(a5)
		rts
