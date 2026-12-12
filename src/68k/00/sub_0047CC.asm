; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0047CC: 0047CC-0047F0 (confirmed: executed in the CDL runs)

sub_0047CC:
		bclr.b  #$00,($B14A).w
		beq.s   loc_0047EE
		move.l  #$94009340,d0
		move.l  #$96D89540,d1
		move.w  #$977F,d2
		move.l  #$0080C000,d3
		jsr     ($F200).w
loc_0047EE:
		rts
