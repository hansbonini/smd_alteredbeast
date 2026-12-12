; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007D5E: 007D5E-007D7C (confirmed: executed in the CDL runs)

sub_007D5E:
		subq.b  #$01,$0030(a0)
		cmpi.b  #$0C,$0030(a0)
		bcc.s   loc_007D72
		move.l  #$00000000,$0020(a0)
loc_007D72:
		tst.b   $0030(a0)
		beq.w   sub_004120
		rts
