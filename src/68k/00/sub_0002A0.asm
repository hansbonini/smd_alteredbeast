; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0002A0: 0002A0-00030A (confirmed: executed in the CDL runs)

sub_0002A0:
		bset.b  #$07,$0002(a0)
		beq.s   loc_000280
		move.b  $0024(a0),d0
		beq.s   loc_0002BE
		subq.b  #$01,d0
		beq.s   loc_0002D0
		subq.b  #$01,$0032(a0)
		beq.w   sub_004120
		moveq.l #$08,d0
		bra.s   sub_00023E
loc_0002BE:
		subq.b  #$01,$0032(a0)
		bne.s   loc_0002CE
		addq.b  #$01,$0024(a0)
		move.b  #$08,$0032(a0)
loc_0002CE:
		rts
loc_0002D0:
		subq.b  #$01,$0032(a0)
		bne.s   loc_0002E2
		addq.b  #$01,$0024(a0)
		move.b  #$08,$0032(a0)
		rts
loc_0002E2:
		moveq.l #$04,d0
		bra.w   sub_00023E
loc_0002E8:
		clr.b   $0024(a0)
		moveq.l #$0C,d0
		bsr.w   sub_000266
		cmpi.w  #$0002,$002A(a0)
		beq.s   loc_000302
		move.b  #$08,$0032(a0)
		rts
loc_000302:
		move.b  #$0A,$0032(a0)
		rts
