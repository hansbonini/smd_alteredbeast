; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00377E: 00377E-003788 (confirmed: executed in the CDL runs)

sub_00377E:
		subq.b  #$01,$0032(a0)
		beq.w   loc_0030CC
		rts
