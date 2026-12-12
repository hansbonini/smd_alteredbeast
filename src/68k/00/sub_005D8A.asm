; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005D8A: 005D8A-005DE2 (confirmed: executed in the CDL runs)

sub_005D8A:
		bset.b  #$00,$0036(a0)
		beq.s   loc_005DD6
		cmpi.b  #$02,$0039(a0)
		beq.s   loc_005DBE
		cmpi.w  #$00B0,$0014(a0)
		bcc.s   loc_005DBE
		move.l  #$00000000,$001C(a0)
		move.b  #$04,$0001(a0)
		move.b  #$10,$003A(a0)
		bclr.b  #$00,$0036(a0)
		rts
loc_005DBE:
		move.l  #$FFFFF800,d0
		tst.b   $0010(a0)
		beq.s   loc_005DD0
		move.l  #$FFFE8000,d0
loc_005DD0:
		move.l  d0,$001C(a0)
		rts
loc_005DD6:
		subq.w  #$0008,$000E(a0)
		move.b  #$00,$0010(a0)
		rts
