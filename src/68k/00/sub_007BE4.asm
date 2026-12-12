; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007BE4: 007BE4-007C14 (confirmed: executed in the CDL runs)

sub_007BE4:
		addi.l  #$00004000,$001C(a0)
		cmpi.l  #$01320000,$0014(a0)
		bcc.s   loc_007BF8
		rts
loc_007BF8:
		move.l  #$01320000,$0014(a0)
		move.l  #$FFFC0000,$001C(a0)
		neg.l   $0020(a0)
		move.b  #$01,$0001(a0)
		rts
