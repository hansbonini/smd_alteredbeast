; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003A2A: 003A2A-003A40 (confirmed: executed in the CDL runs)

sub_003A2A:
		moveq.l #$20,d0
		jsr     sub_003CD8(pc)
		moveq.l #$F0,d0
		moveq.l #$a0,d1
		moveq.l #$10,d2
		moveq.l #$01,d3
		jsr     sub_003B50(pc)
		jmp     sub_003D1C(pc)
