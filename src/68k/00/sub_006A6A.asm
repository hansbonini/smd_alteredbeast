; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006A6A: 006A6A-006A9C (confirmed: executed in the CDL runs)

sub_006A6A:
		bsr.w   sub_00224C
		bne.w   loc_006CB0
		move.w  #$0038,d1
		bsr.w   sub_0062DA
		bne.w   loc_006C26
		bsr.w   sub_006AD2
		tst.l   $0020(a0)
		bne.s   loc_006A8A
		rts
loc_006A8A:
		subq.b  #$01,$0034(a0)
		beq.w   loc_006C0A
		bsr.w   sub_006A9C
		jmp     (sub_00419A).l
