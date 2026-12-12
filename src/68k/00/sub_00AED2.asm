; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00AED2: 00AED2-00AEF8 (confirmed: executed in the CDL runs)

sub_00AED2:
		move.b  #$01,(a0)
		bset.b  #$07,$0025(a0)
		move.b  #$1F,$0024(a0)
		move.l  #$FFF80000,$001C(a0)
		move.w  #$01A8,$0014(a0)
		move.w  #$0090,$0018(a0)
loc_00AEF6:
		rts
