; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007BB0: 007BB0-007BE4 (confirmed: executed in the CDL runs)

sub_007BB0:
		jsr     (sub_00224C).l
		bne.w   loc_007C52
		subq.b  #$01,$0034(a0)
		beq.s   loc_007BC2
		rts
loc_007BC2:
		move.l  $0030(a0),$0020(a0)
		move.l  #$FFFD0000,$001C(a0)
		subq.w  #$0008,$000E(a0)
		move.b  #$02,$0001(a0)
		bclr.b  #$01,$0002(a0)
		bra.w   sub_00419A
