; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007984: 007984-0079B2 (confirmed: executed in the CDL runs)

sub_007984:
		subq.b  #$01,$0034(a0)
		bne.w   sub_00419A
		bset.b  #$01,$0002(a0)
		move.b  #$04,$0001(a0)
		move.l  $0030(a0),$0020(a0)
		subi.w  #$0010,$000E(a0)
		move.b  #$04,$0011(a0)
		move.b  #$04,$0012(a0)
		rts
