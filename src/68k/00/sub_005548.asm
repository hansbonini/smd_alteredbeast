; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005548: 005548-005568 (confirmed: executed in the CDL runs)

sub_005548:
		addi.l  #$00006000,$001C(a0)
		move.b  $002E(a0),d1
		beq.s   loc_005558
		rts
loc_005558:
		move.b  #$01,$002E(a0)
		move.b  #$02,$0012(a0)
		bra.w   sub_00419A
