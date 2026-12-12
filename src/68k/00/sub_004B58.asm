; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_004B58: 004B58-004B6E (confirmed: executed in the CDL runs)

sub_004B58:
		andi.w  #$000F,d5
		addi.w  #$0030,d5
		cmpi.w  #$0039,d5
		bls.s   loc_004B68
		addq.b  #$07,d5
loc_004B68:
		add.w   ($B106).w,d5
		rts
