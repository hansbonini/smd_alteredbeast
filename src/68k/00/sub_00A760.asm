; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00A760: 00A760-00A76A (confirmed: executed in the CDL runs)

sub_00A760:
		movem.l d0/a0,-(a7)
		movea.l ($B100).w,a0
		jmp     (a0)
