; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B036: 00B036-00B058 (confirmed: executed in the CDL runs)

sub_00B036:
		move.l  #$94229360,d0
		move.l  #$96949500,d1
		move.w  #$977F,d2
		move.l  #$00804020,d3
		jsr     ($F200).w
		movea.l ($B16C).w,a6
		jmp     sub_0047B0(pc)
