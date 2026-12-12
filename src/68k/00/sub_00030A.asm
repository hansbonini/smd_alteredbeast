; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00030A: 00030A-000354 (confirmed: executed in the CDL runs)

sub_00030A:
		bset.b  #$07,$0002(a0)
		beq.s   loc_0002E8
		move.b  $0024(a0),d0
		beq.s   loc_00032A
		subq.b  #$01,d0
		beq.s   loc_00033C
		subq.b  #$01,$0032(a0)
		beq.w   sub_004120
		moveq.l #$14,d0
		bra.w   sub_00023E
loc_00032A:
		subq.b  #$01,$0032(a0)
		bne.s   loc_00033A
		addq.b  #$01,$0024(a0)
		move.b  #$08,$0032(a0)
loc_00033A:
		rts
loc_00033C:
		subq.b  #$01,$0032(a0)
		bne.s   loc_00034E
		addq.b  #$01,$0024(a0)
		move.b  #$08,$0032(a0)
		rts
loc_00034E:
		moveq.l #$10,d0
		bra.w   sub_00023E
