; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007098: 007098-00711C (confirmed: executed in the CDL runs)

sub_007098:
		bsr.w   sub_00419A
		bsr.w   sub_00224C
		bne.s   loc_0070A4
		rts
loc_0070A4:
		subq.b  #$03,d0
		bne.s   loc_0070CE
		btst.b  #$05,$0003(a1)
		bne.w   loc_007114
		move.l  #$00000000,$001C(a0)
		move.b  #$00,$0001(a0)
		move.w  #$0000,$000E(a0)
		move.b  d1,$002A(a0)
		bra.w   sub_00711C
loc_0070CE:
		move.l  $0018(a1),d2
		btst.b  #$02,$000F(a0)
		beq.s   loc_0070E2
		cmp.l   $0030(a0),d2
		bcs.s   loc_0070EA
		rts
loc_0070E2:
		cmp.l   $0030(a0),d2
		bcc.s   loc_0070EA
		rts
loc_0070EA:
		cmpi.b  #$01,$0001(a0)
		beq.s   loc_0070F6
		addq.w  #$0008,$000E(a0)
loc_0070F6:
		move.l  #$00000000,$0020(a0)
		move.l  #$FFFA0000,$001C(a0)
		move.b  #$03,$0001(a0)
		bset.b  #$01,$0002(a0)
		rts
loc_007114:
		bsr.w   sub_00711C
		bra.w   loc_0064E4
