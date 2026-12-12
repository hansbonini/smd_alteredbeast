; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006AD2: 006AD2-006B2A (confirmed: executed in the CDL runs)

sub_006AD2:
		move.w  #$0070,d1
		jsr     (sub_0062DA).l
		beq.s   loc_006AFE
		btst.b  #$01,$0002(a1)
		beq.s   loc_006AFE
		btst.b  #$00,$0025(a1)
		bne.s   loc_006AF6
		btst.l  #$07,d0
		bne.s   loc_006AFE
		bra.s   loc_006B1A
loc_006AF6:
		btst.l  #$07,d0
		beq.s   loc_006AFE
		bra.s   loc_006B1A
loc_006AFE:
		tst.b   $0035(a0)
		beq.s   loc_006B12
		subq.b  #$01,$0035(a0)
		move.l  #$00000000,$0020(a0)
		rts
loc_006B12:
		move.l  $0030(a0),$0020(a0)
		rts
loc_006B1A:
		move.l  #$00000000,$0020(a0)
		move.b  #$20,$0035(a0)
		rts
