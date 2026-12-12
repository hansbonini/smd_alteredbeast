; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00BA82: 00BA82-00BAA6 (confirmed: executed in the CDL runs)

sub_00BA82:
		move.w  #$003C,($B150).w
		addq.b  #$04,($B152).w
		move.w  #$921C,($00C00004).l
		move.w  #$8238,($00C00004).l
		move.w  #$8406,($00C00004).l
		rts
