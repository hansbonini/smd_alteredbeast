; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003942: 003942-00394E (confirmed: executed in the CDL runs)

sub_003942:
		clr.l   $001C(a0)
		bclr.b  #$07,$0025(a0)
		rts
