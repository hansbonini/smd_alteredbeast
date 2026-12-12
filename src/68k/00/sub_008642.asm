; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008642: 008642-0086B0 (confirmed: executed in the CDL runs)

sub_008642:
		move.w  #$0006,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
loc_008654:
		move.w  #$0000,d1
		bsr.w   sub_00637C
		move.l  #$FFFF0000,d2
		move.w  #$0004,d3
		btst.l  #$07,d0
		beq.s   loc_008676
		move.l  #$00010000,d2
		move.w  #$0008,d3
loc_008676:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		rts
loc_008680:
		move.w  #$FFE1,$002C(a0)
		move.l  #Anim_03FCDC,d1
		move.b  #$01,d2
		move.b  #$02,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$01,$0001(a0)
		move.b  #$04,$0011(a0)
		move.b  #$04,$0012(a0)
		rts
