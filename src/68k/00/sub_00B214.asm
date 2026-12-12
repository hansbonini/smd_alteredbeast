; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B214: 00B214-00B230 (confirmed: executed in the CDL runs)

sub_00B214:
		asl.w   #$06,d0
		bne.s   loc_00B21C
		move.w  #$0040,d0
loc_00B21C:
		lea     (Tiles_07FBE8).l,a6
		lea     $00(a6,d0.w),a6
		move.w  #$001F,d6
		bsr.w   sub_004656
		rts
