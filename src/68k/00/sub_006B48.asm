; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006B48: 006B48-006B6C (confirmed: executed in the CDL runs)

sub_006B48:
		bsr.w   sub_00224C
		bne.w   loc_006CB0
		tst.b   $0034(a0)
		beq.s   loc_006B5C
		subq.b  #$01,$0034(a0)
		rts
loc_006B5C:
		bsr.w   sub_00419A
		cmpi.b  #$03,$0010(a0)
		beq.w   loc_006C66
		rts
