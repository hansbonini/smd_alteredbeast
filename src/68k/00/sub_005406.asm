; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005406: 005406-00541C (confirmed: executed in the CDL runs)

sub_005406:
		bsr.w   sub_00224C
		subq.b  #$01,$0030(a0)
		bne.w   sub_00419A
		bsr.w   sub_0062BC
		jmp     (sub_004120).l
