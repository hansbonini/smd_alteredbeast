; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005568: 005568-00558E (confirmed: executed in the CDL runs)

sub_005568:
		move.l  #$FFFE8000,d1
		btst.b  #$02,$000F(a0)
		bne.s   loc_00557C
		move.l  #$00018000,d1
loc_00557C:
		move.l  d1,$001C(a0)
		move.b  #$0A,$0030(a0)
		move.b  #$02,$0001(a0)
		rts
