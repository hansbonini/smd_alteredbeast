; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0097C8: 0097C8-0097FC (confirmed: executed in the CDL runs)

sub_0097C8:
		tst.b   ($B619).w
		beq.s   loc_0097FA
		btst.b  #$02,($B618).w
		beq.s   loc_0097FA
		bclr.b  #$01,($B618).w
		bclr.b  #$02,($B618).w
		move.b  #$00,($B619).w
		addq.b  #$01,($B61B).w
		cmpi.b  #$02,($B61B).w
		bne.s   loc_0097FA
		bset.b  #$03,($B618).w
loc_0097FA:
		rts
