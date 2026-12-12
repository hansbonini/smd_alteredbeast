; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005718: 005718-005764 (confirmed: executed in the CDL runs)

sub_005718:
		move.w  #$0008,d7
		cmpa.l  #$FFFFD000,a1
		beq.w   sub_004C32
		bra.w   sub_004C2C
loc_00572A:
		move.l  #Anim_03F454,d1
		move.b  #$02,d2
		move.b  #$02,d3
		bsr.w   sub_00627A
		bsr.w   sub_0062B0
		move.b  #$04,$0011(a0)
		move.b  #$04,$0012(a0)
		move.b  #$01,$0001(a0)
		btst.b  #$02,$000F(a0)
		bne.s   loc_005762
		addi.l  #$FFE80000,$0014(a0)
loc_005762:
		rts
