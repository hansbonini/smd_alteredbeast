; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B9EE: 00B9EE-00BA0E (confirmed: executed in the CDL runs)

sub_00B9EE:
		move.w  ($FE12).w,d0
		addq.w  #$0001,d0
		andi.w  #$0003,d0
		beq.s   loc_00BA00
		jsr     (sub_0048C0).l
loc_00BA00:
		move.b  #$20,($B140).w
		bset.b  #$07,($B104).w
		bra.s   loc_00B9D8
