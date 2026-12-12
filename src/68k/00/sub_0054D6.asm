; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0054D6: 0054D6-00551A (confirmed: executed in the CDL runs)

sub_0054D6:
		bset.b  #$07,$002E(a0)
		beq.w   sub_00419A
		subq.b  #$01,$0030(a0)
		beq.w   sub_004120
		rts
loc_0054EA:
		move.w  #$FFF6,$002C(a0)
		move.l  #Anim_03F252,d1
		move.b  #$04,d2
		move.b  #$04,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$10,$0011(a0)
		move.b  #$10,$0012(a0)
		move.b  #$01,$0001(a0)
		rts
