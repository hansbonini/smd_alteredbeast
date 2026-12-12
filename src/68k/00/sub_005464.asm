; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005464: 005464-0054D6 (confirmed: executed in the CDL runs)

sub_005464:
		move.l  #$00000000,$001C(a0)
		move.l  #$00000001,$0020(a0)
		bsr.w   sub_00642E
		beq.s   loc_0054A6
		subq.b  #$01,d0
		bne.s   loc_0054BE
		tst.b   d5
		beq.s   loc_005496
		btst.b  #$02,$000F(a0)
		bne.s   loc_0054A6
		move.l  #$00000000,$0020(a0)
		bra.w   loc_0054A6
loc_005496:
		btst.b  #$02,$000F(a0)
		beq.s   loc_0054A6
		move.l  #$00000000,$0020(a0)
loc_0054A6:
		move.w  #$0000,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcs.s   loc_0054BC
		move.l  #$00020000,$001C(a0)
loc_0054BC:
		rts
loc_0054BE:
		cmpi.b  #$11,$0000(a1)
		bne.s   loc_0054BC
		move.l  $0014(a1),d1
		addi.l  #$FFC00000,d1
		move.l  d1,$0014(a0)
		rts
