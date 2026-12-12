; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0047B6: 0047B6-0047CC (confirmed: executed in the CDL runs)

sub_0047B6:
		moveq.l #$00,d0
		moveq.l #$00,d1
		move.b  (a6)+,d0
		lea     ($B080).w,a1
		adda.w  d0,a1
		move.b  (a6)+,d0
loc_0047C4:
		move.w  (a6)+,(a1)+
		dbf     d0,loc_0047C4
		rts
