; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00AC3E: 00AC3E-00AD54 (confirmed: executed in the CDL runs)

sub_00AC3E:
		bset.b  #$07,$0002(a0)
		beq.w   loc_00AD38
		cmpi.b  #$03,$0001(a0)
		beq.s   loc_00AC98
		cmpi.b  #$02,$0001(a0)
		beq.s   loc_00ACA4
		cmpi.b  #$04,$0001(a0)
		beq.s   loc_00AC9A
		cmpi.b  #$01,($B629).w
		beq.w   loc_00AD12
		cmpi.b  #$02,($B629).w
		beq.w   loc_00AD28
		jsr     (sub_00224C).l
		cmpi.b  #$02,d0
		beq.w   loc_00AD0C
		cmpi.b  #$03,d0
		beq.w   loc_00AD0C
		tst.b   $0001(a0)
		beq.s   loc_00ACDA
		subq.w  #$0001,$0030(a0)
		beq.w   loc_00AD22
loc_00AC98:
		rts
loc_00AC9A:
		cmpi.w  #$0060,$0014(a0)
		bcs.s   loc_00ACAE
		rts
loc_00ACA4:
		cmpi.w  #$0170,$0014(a0)
		bcc.s   loc_00ACAE
		rts
loc_00ACAE:
		move.b  #$00,($B629).w
		cmpi.b  #$01,$0032(a0)
		bne.w   sub_004120
		cmpi.b  #$08,($B624).w
		bne.s   loc_00ACD0
		move.b  #$01,($B628).w
		bra.w   sub_004120
loc_00ACD0:
		move.b  #$00,($B623).w
		bra.w   sub_004120
loc_00ACDA:
		subq.b  #$01,$0030(a0)
		bne.s   loc_00AD0A
		cmpi.b  #$08,($B624).w
		bne.s   loc_00ACF6
		move.b  #$03,$0001(a0)
		move.b  #$01,($B628).w
		bra.s   loc_00AD02
loc_00ACF6:
		move.b  #$01,$0001(a0)
		move.w  #$0100,$0030(a0)
loc_00AD02:
		move.l  #$00000000,$001C(a0)
loc_00AD0A:
		rts
loc_00AD0C:
		move.b  #$01,($B629).w
loc_00AD12:
		move.b  #$02,$0001(a0)
		move.l  #$00038000,$001C(a0)
		rts
loc_00AD22:
		move.b  #$02,($B629).w
loc_00AD28:
		move.b  #$04,$0001(a0)
		move.l  #$FFFC8000,$001C(a0)
		rts
loc_00AD38:
		move.l  #$00020000,$001C(a0)
		move.l  #Anim_04C096,$000a(a0)
		move.w  #$0000,$000E(a0)
		jmp     (sub_00419A).l
