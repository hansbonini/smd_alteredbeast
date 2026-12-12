; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003CE4: 003CE4-003D00 (confirmed: executed in the CDL runs)

sub_003CE4:
		move.w  $002A(a0),d1
		asl.w   #$02,d1
		movea.l PlayerAnimTable(pc,d1.w),a1
		btst.b  #$00,$0025(a0)
		beq.s   loc_003CFA
		addi.w  #$004C,d0
loc_003CFA:
		movea.l $00(a1,d0.w),a1
		rts
