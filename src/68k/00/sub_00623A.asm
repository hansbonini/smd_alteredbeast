; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00623A: 00623A-00625A (confirmed: executed in the CDL runs)

sub_00623A:
		tst.b   $0034(a0)
		beq.s   loc_00624E
		move.l  $0030(a0),d1
		add.l   d1,$001C(a0)
		subq.b  #$01,$0034(a0)
		rts
loc_00624E:
		neg.l   $0030(a0)
		move.b  $0035(a0),$0034(a0)
		rts
