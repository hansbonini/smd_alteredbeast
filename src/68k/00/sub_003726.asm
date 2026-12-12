; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003726: 003726-003736 (confirmed: executed in the CDL runs)

sub_003726:
		moveq.l #$04,d0
		jsr     sub_003CD8(pc)
		subq.b  #$01,$0032(a0)
		beq.w   sub_0030C6
		rts
