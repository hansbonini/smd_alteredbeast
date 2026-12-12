; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C3CE: 00C3CE-00C3DE (confirmed: executed in the CDL runs)

sub_00C3CE:
		sub.w   d0,d6
		cmpi.w  #$0009,d6
		bcc.s   loc_00C3DC
		addq.w  #$0008,d6
		asl.w   #$08,d5
		move.b  (a0)+,d5
loc_00C3DC:
		rts
