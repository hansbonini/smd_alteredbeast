; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0049EC: 0049EC-004A50 (confirmed: executed in the CDL runs)

sub_0049EC:
		bclr.b  #$07,($FE1A).w
		move.w  ($FE1A).w,d0
		add.w   d0,d0
		add.w   ($FE1A).w,d0
		add.w   d0,d0
		lea     PcmTable-$6(pc,d0.w),a5
		move.w  (a5)+,d0
		movea.l (a5),a5
		move.w  ($FE1E).w,d7
		move.w  #$0100,($00A11100).l
loc_004A12:
		btst.b  #$00,($00A11100).l
		bne.s   loc_004A12
		lea     ($00A00000).l,a6
loc_004A22:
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
		dbf     d0,loc_004A22
		move.b  d7,($00A0017F).l
		bra.w   loc_004978
