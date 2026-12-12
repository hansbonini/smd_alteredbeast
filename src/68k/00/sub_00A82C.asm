; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00A82C: 00A82C-00A83A (confirmed: executed in the CDL runs)

sub_00A82C:
		jsr     sub_0048F2(pc)
		jsr     sub_009DEA(pc)
		move.b  #$04,($B140).w
