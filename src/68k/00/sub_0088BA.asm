; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0088BA: 0088BA-008910 (confirmed: executed in the CDL runs)

sub_0088BA:
		bsr.w   sub_00419A
		tst.b   $002A(a0)
		bne.w   sub_004120
		rts
loc_0088C8:
		move.l  #$00000000,$0020(a0)
		move.l  #$00010000,$001C(a0)
		move.b  #$06,$0001(a0)
		rts
loc_0088E0:
		movea.l $0030(a0),a1
		move.b  #$01,$002A(a1)
loc_0088EA:
		bclr.b  #$01,$0002(a0)
		subq.b  #$01,d0
		beq.s   loc_0088FC
		subq.b  #$01,d0
		beq.s   loc_008940
		bra.w   loc_008968
loc_0088FC:
		move.b  #$08,$0001(a0)
		move.l  #$FFFB0000,$001C(a0)
		move.b  #$13,$0034(a0)
