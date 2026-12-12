; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00AE6A: 00AE6A-00AED2 (confirmed: executed in the CDL runs)

sub_00AE6A:
		lea     ($CF00).w,a0
		moveq.l #$3F,d0
loc_00AE70:
		clr.l   (a0)+
		dbf     d0,loc_00AE70
		bset.b  #$07,($B200).w
		move.b  ($B121).w,($CF10).w
		move.b  ($B127).w,($CF50).w
		bset.b  #$00,($B18E).w
		bne.s   loc_00AEC0
		btst.b  #$07,($B104).w
		bne.s   loc_00AEA0
		clr.l   ($B122).w
		clr.l   ($B128).w
loc_00AEA0:
		move.w  ($FE06).w,d0
		move.w  d0,($B120).w
		move.w  d0,($B126).w
		tst.w   ($FE14).w
		bne.s   loc_00AEC0
		move.b  #$2C,($E340).w
		andi.b  #$9F,($B15C).w
		rts
loc_00AEC0:
		lea     ($D000).w,a0
		bsr.s   sub_00AED2
		btst.b  #$00,($B104).w
		beq.s   loc_00AEF6
		lea     ($D040).w,a0
