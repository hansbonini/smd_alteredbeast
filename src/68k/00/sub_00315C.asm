; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00315C: 00315C-003168 (confirmed: executed in the CDL runs)

sub_00315C:
		andi.b  #$81,$0002(a0)
		moveq.l #$00,d0
		bra.w   sub_003CD8
