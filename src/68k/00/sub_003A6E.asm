; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003A6E: 003A6E-003A7E (confirmed: executed in the CDL runs)

sub_003A6E:
		jsr     sub_00301E(pc)
		move.b  #$20,$0024(a0)
		moveq.l #$20,d0
		jmp     sub_003CD8(pc)
