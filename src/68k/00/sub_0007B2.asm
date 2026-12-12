; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0007B2: 0007B2-0007D2 (confirmed: executed in the CDL runs)

sub_0007B2:
		move.w  d7,d6
		btst.l  #$07,d6
		beq.s   loc_0007BC
		not.w   d7
loc_0007BC:
		andi.l  #$0000007F,d7
		lsl.w   #$01,d7
		move.w  data_0007D2(pc,d7.w),d7
		btst.l  #$08,d6
		beq.s   loc_0007D0
		neg.l   d7
loc_0007D0:
		rts
