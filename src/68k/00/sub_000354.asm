; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_000354: 000354-00036E (confirmed: executed in the CDL runs)

sub_000354:
		move.w  -$0068(a0),d0
		add.w   $0028(a0),d0
		move.w  d0,$0018(a0)
		move.w  -$006C(a0),d0
		add.w   $0026(a0),d0
		move.w  d0,$0014(a0)
		rts
