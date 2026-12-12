; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005EA6: 005EA6-005F18 (confirmed: executed in the CDL runs)

sub_005EA6:
		move.w  #$0000,d1
		bsr.w   sub_00637C
		bne.s   loc_005EBA
		move.l  #$00000000,$0020(a0)
		rts
loc_005EBA:
		move.l  #$FFFE8000,d2
		move.w  #$0004,d1
		btst.l  #$07,d0
		beq.s   loc_005ED4
		move.l  #$00018000,d2
		move.w  #$0008,d1
loc_005ED4:
		move.l  d2,$0020(a0)
		move.w  d1,$000E(a0)
		move.w  $0014(a0),d0
		addi.w  #$0020,d0
		sub.w   $0014(a1),d0
		bcs.s   loc_005EF2
		bset.b  #$02,$0036(a0)
		bra.s   loc_005F08
loc_005EF2:
		move.w  $0018(a1),d0
		sub.w   $0018(a0),d0
		btst.l  #$07,d0
		beq.s   loc_005F02
		neg.w   d0
loc_005F02:
		subi.w  #$0030,d0
		bcc.s   loc_005F16
loc_005F08:
		bset.b  #$01,$0036(a0)
		move.l  #$00010000,$001C(a0)
loc_005F16:
		rts
