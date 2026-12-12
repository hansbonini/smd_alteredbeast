; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00670C: 00670C-0067CC (confirmed: executed in the CDL runs)

sub_00670C:
		bset.b  #$07,$0002(a0)
		beq.w   loc_0069AA
loc_006716:
		move.b  $002E(a0),d1
		bne.w   loc_0068E2
		move.b  $0031(a0),d1
		bne.s   loc_00676C
		bsr.w   sub_00224C
		beq.s   loc_00676C
		subq.b  #$03,d0
		beq.w   loc_00686A
		tst.b   $002B(a0)
		beq.s   loc_00676C
		move.l  $0020(a0),d1
		beq.s   loc_00675C
		btst.b  #$07,$001D(a0)
		beq.s   loc_006764
		move.l  #$00010000,d2
		btst.b  #$07,$0020(a0)
		bne.s   loc_006758
		move.l  #$FFFF0000,d2
loc_006758:
		move.l  d2,$0020(a0)
loc_00675C:
		move.l  #$FFFE0000,$001C(a0)
loc_006764:
		move.b  #$01,$0031(a0)
		rts
loc_00676C:
		btst.b  #$07,$001D(a0)
		bne.w   loc_006830
		bsr.w   sub_00642E
		beq.s   loc_006786
		cmpi.b  #$02,d0
		beq.s   loc_006796
		neg.l   $0020(a0)
loc_006786:
		move.w  #$0000,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcc.w   loc_00683E
loc_006796:
		move.b  #$00,$0031(a0)
		move.l  #$00000000,$001C(a0)
		move.l  #$00000000,$0020(a0)
		andi.l  #$FFF00000,$0014(a0)
		bclr.b  #$01,$0002(a0)
		move.b  $002A(a0),d1
		subq.b  #$01,d1
		beq.s   loc_0067DE
		subq.b  #$01,d1
		beq.s   loc_0067FC
		move.b  #$00,$0010(a0)
