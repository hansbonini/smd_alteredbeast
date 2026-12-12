; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B058: 00B058-00B074 (confirmed: executed in the CDL runs)

sub_00B058:
		move.l  #$94039340,d0
		move.l  #$96B69560,d1
		move.w  #$977F,d2
		move.l  #$00815780,d3
		jsr     ($F200).w
		rts
