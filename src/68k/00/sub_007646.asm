; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007646: 007646-00767C (confirmed: executed in the CDL runs)

sub_007646:
		move.l  #$00000000,$001C(a0)
		bsr.w   sub_00419A
		cmpi.w  #$00C0,$0014(a0)
		bcs.s   loc_007672
		bsr.w   sub_00224C
		bne.w   loc_0076D2
		tst.b   $0010(a0)
		beq.s   loc_007670
		move.l  #$FFFF0000,$001C(a0)
loc_007670:
		rts
loc_007672:
		move.b  #$01,$0001(a0)
		bra.w   loc_0077F2
