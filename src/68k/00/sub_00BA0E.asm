; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00BA0E: 00BA0E-00BA34 (confirmed: executed in the CDL runs)

sub_00BA0E:
		subq.w  #$0001,($B282).w
		bne.w   loc_00BA26
		bsr.s   sub_00BA42
		addi.w  #$0010,($B280).w
		cmpi.w  #$0040,($B280).w
		beq.s   loc_00BA28
loc_00BA26:
		rts
loc_00BA28:
		move.w  #$0078,($B150).w
loc_00BA2E:
		addq.b  #$04,($B152).w
loc_00BA32:
		rts
