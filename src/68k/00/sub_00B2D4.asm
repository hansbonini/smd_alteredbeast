; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B2D4: 00B2D4-00B348 (confirmed: executed in the CDL runs)

sub_00B2D4:
		move.b  #$01,($B803).w
		move.b  #$02,($B80B).w
		move.l  #$00910D03,($B810).w
		move.l  #$A5F00001,($B814).w
		move.l  #$00910504,($B818).w
		move.l  #$C5F80001,($B81C).w
		move.l  #$00910505,($B820).w
		move.l  #$A5FC0001,($B824).w
		btst.b  #$06,($B104).w
		bne.s   loc_00B346
		btst.b  #$01,($B104).w
		bne.s   loc_00B32C
		tst.b   ($D000).w
		beq.s   loc_00B32C
		move.w  #$0090,($B816).w
loc_00B32C:
		btst.b  #$02,($B104).w
		bne.s   loc_00B346
		tst.b   ($D040).w
		beq.s   loc_00B346
		move.w  #$0170,($B81E).w
		move.w  #$0180,($B826).w
loc_00B346:
		rts
