; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B420: 00B420-00B46E (confirmed: executed in the CDL runs)

sub_00B420:
		bsr.w   sub_00B2D4
		move.b  #$FF,($B15C).w
		btst.b  #$02,($B104).w
		beq.s   loc_00B438
		bclr.b  #$04,($B15C).w
loc_00B438:
		move.w  #$FFFF,($B198).w
		move.w  #$9202,($00C00004).l
		move.w  #$8AA0,($00C00004).l
		andi.w  #$F8FF,sr
		move.l  #sub_00AEF8,($b100).w
		bset.b  #$04,($B10B).w
		move.w  ($B10A).w,d0
		move.w  d0,($00C00004).l
		bra.w   sub_0046DC
