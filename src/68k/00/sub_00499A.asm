; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00499A: 00499A-0049DC (confirmed: executed in the CDL runs)

sub_00499A:
		tst.w   ($FE1A).w
		beq.s   loc_0049DA
		bmi.s   sub_0049EC
		move.b  ($FE20).w,d0
		andi.w  #$007F,d0
		cmpi.w  #$000F,d0
		bhi.s   loc_0049B6
		move.b  data_0049DC(pc,d0.w),($FE20).w
loc_0049B6:
		move.w  #$0100,($00A11100).l
loc_0049BE:
		btst.b  #$00,($00A11100).l
		bne.s   loc_0049BE
		tst.b   ($00A0017F).l
		beq.w   loc_00492E
		move.w  #$0000,($00A11100).l
loc_0049DA:
		rts
