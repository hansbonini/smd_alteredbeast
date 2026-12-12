; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_007DD8: 007DD8-007E80 (confirmed: executed in the CDL runs)

sub_007DD8:
		jsr     (sub_00224C).l
		bne.w   loc_008030
		addi.l  #$00004000,$001C(a0)
		btst.b  #$07,$001D(a0)
		beq.s   loc_007DF4
		rts
loc_007DF4:
		move.w  #$0000,d0
		move.w  #$0000,d1
		jsr     (sub_00063A).l
		bcs.s   loc_007E3C
		cmpi.w  #$000A,$000E(a0)
		bcs.s   loc_007E0E
		rts
loc_007E0E:
		move.w  #$0030,d1
		bsr.w   sub_00637C
		bne.s   loc_007E1A
		rts
loc_007E1A:
		move.w  #$000C,d2
		btst.l  #$07,d0
		beq.s   loc_007E28
		move.w  #$0010,d2
loc_007E28:
		move.w  d2,$000E(a0)
		bset.b  #$01,$0002(a0)
		move.b  #$00,$0010(a0)
		bra.w   sub_00419A
loc_007E3C:
		move.l  #$00000000,$001C(a0)
		cmpi.w  #$000A,$000E(a0)
		bcc.s   loc_007E64
		bsr.w   sub_008000
		move.b  #$01,$0001(a0)
		move.b  #$00,$0010(a0)
		move.b  #$10,$0031(a0)
		rts
loc_007E64:
		move.b  #$00,$0010(a0)
		move.b  #$20,$0030(a0)
		bsr.w   sub_00814C
		move.b  #$03,$0001(a0)
		neg.l   $0020(a0)
		rts
