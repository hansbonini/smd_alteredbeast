; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005DE2: 005DE2-005E38 (confirmed: executed in the CDL runs)

sub_005DE2:
		bset.b  #$00,$0036(a0)
		beq.s   loc_005E18
		cmpi.b  #$03,$0010(a0)
		bne.s   loc_005E16
		cmpi.b  #$01,$0012(a0)
		bne.s   loc_005E16
		subq.b  #$01,$0037(a0)
		bne.s   loc_005E16
		bclr.b  #$00,$0036(a0)
		bclr.b  #$01,$0002(a0)
		move.b  #$03,$0001(a0)
		addq.b  #$01,$0039(a0)
loc_005E16:
		rts
loc_005E18:
		bset.b  #$01,$0002(a0)
		addq.w  #$0008,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0037(a0)
		move.l  #$00000000,$0020(a0)
		rts
