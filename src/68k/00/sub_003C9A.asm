; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003C9A: 003C9A-003CA4 (confirmed: executed in the CDL runs)

sub_003C9A:
		clr.b   $0010(a0)
		move.b  #$01,$0012(a0)
