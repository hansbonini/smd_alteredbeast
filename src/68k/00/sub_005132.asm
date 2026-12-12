; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005132: 005132-00518C (confirmed: executed in the CDL runs)

sub_005132:
		subq.b  #$01,$0034(a0)
		beq.s   loc_00513A
		rts
loc_00513A:
		move.b  #$08,$0034(a0)
		moveq.l #$AB,d7
		bra.w   sub_004AF2
loc_005146:
		tst.b   $0028(a0)
		beq.w   loc_0064B6
		move.b  #$01,$0034(a0)
		move.b  #$31,$0030(a0)
		move.b  #$01,$0011(a0)
		move.b  #$01,$0012(a0)
		move.b  $002B(a0),$0032(a0)
		move.b  #$00,$002B(a0)
		move.l  #Anim_03F200,d1
		move.b  #$00,d2
		move.b  #$04,d3
		bsr.w   sub_00627A
		move.b  #$01,$0001(a0)
		rts
