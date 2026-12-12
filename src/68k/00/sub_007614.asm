; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007614: 007614-007646 (confirmed: executed in the CDL runs)

sub_007614:
		move.w  $0038(a0),d1
		cmp.w   $0014(a0),d1
		bcs.s   loc_00762C
		bsr.w   sub_00224C
		cmpi.b  #$03,d0
		beq.w   loc_0076D2
		rts
loc_00762C:
		move.b  #$03,$0001(a0)
		move.l  #$00000000,$001C(a0)
		subq.w  #$0008,$000E(a0)
		bclr.b  #$01,$0002(a0)
		rts
