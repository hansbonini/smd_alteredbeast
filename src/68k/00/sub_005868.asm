; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005868: 005868-0058F2 (confirmed: executed in the CDL runs)

sub_005868:
		bsr.w   sub_00224C
		bne.w   loc_005AC2
		btst.b  #$07,$001D(a0)
		bne.s   loc_005880
		cmpi.b  #$08,$001D(a0)
		bcc.s   loc_005888
loc_005880:
		addi.l  #$00006000,$001C(a0)
loc_005888:
		btst.b  #$07,$001D(a0)
		beq.s   loc_005892
		rts
loc_005892:
		bsr.w   sub_00642E
		beq.s   loc_0058A4
		subq.b  #$01,d0
		bne.s   loc_0058B4
		move.l  #$00000000,$0020(a0)
loc_0058A4:
		move.w  #$0000,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcs.s   loc_0058B4
		rts
loc_0058B4:
		andi.l  #$FFF00000,$0014(a0)
		move.l  #$00000000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		move.b  $0001(a0),d2
		move.b  #$03,$0001(a0)
		cmpi.b  #$07,d2
		bne.s   loc_0058DE
		rts
loc_0058DE:
		subq.w  #$0008,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0012(a0)
		bra.w   sub_00419A
