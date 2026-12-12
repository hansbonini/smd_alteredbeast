; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00491C: 00491C-00499A (confirmed: executed in the CDL runs)

sub_00491C:
		move.w  #$0100,($00A11100).l
loc_004924:
		btst.b  #$00,($00A11100).l
		bne.s   loc_004924
loc_00492E:
		clr.l   ($FE1A).w
		clr.w   ($FE26).w
		lea     (SoundDriver).l,a5
		lea     ($00A00000).l,a6
		move.w  #$01CB,d0
loc_004946:
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		move.b  (a5)+,(a6)+
		dbf     d0,loc_004946
		lea     ($00A01D03).l,a6
		lea     ($FE20).w,a5
		move.b  (a5),(a6)+
		move.b  (a5),(a6)+
loc_004978:
		move.w  #$0000,($00A11200).l
		move.w  #$0000,($00A11100).l
		moveq.l #$09,d0
loc_00498A:
		nop
		dbf     d0,loc_00498A
		move.w  #$0100,($00A11200).l
		rts
