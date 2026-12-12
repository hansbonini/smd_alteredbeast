; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0057E4: 0057E4-005868 (confirmed: executed in the CDL runs)

sub_0057E4:
		bsr.w   sub_00224C
		bne.w   loc_005AC2
		bsr.w   sub_00642E
		cmpi.b  #$02,d0
		beq.s   loc_005806
		move.w  #$0000,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcc.w   loc_005A6A
loc_005806:
		subq.b  #$01,$0035(a0)
		bne.w   sub_00419A
		move.b  $002B(a0),$0035(a0)
		move.w  #$0058,d1
		bsr.w   sub_00637C
		bne.w   loc_005A82
		move.w  #$0000,d1
		bsr.w   sub_00637C
		move.l  #$FFFE8000,d2
		move.w  #$000C,d3
		btst.l  #$07,d0
		beq.s   loc_005842
		move.l  #$00018000,d2
		move.w  #$0010,d3
loc_005842:
		move.l  d2,$0020(a0)
		move.w  d3,$000E(a0)
		move.l  #$FFFC0000,$001C(a0)
		move.b  #$04,$0001(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		bra.w   sub_00419A
