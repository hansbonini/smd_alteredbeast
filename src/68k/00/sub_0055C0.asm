; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0055C0: 0055C0-00560E (confirmed: executed in the CDL runs)

sub_0055C0:
		bsr.w   sub_00224C
		beq.s   loc_0055CC
		cmpi.b  #$01,d0
		bne.s   loc_0055FA
loc_0055CC:
		subq.b  #$01,$0030(a0)
		bne.w   sub_00419A
		move.l  #$00018000,d1
		btst.b  #$02,$000F(a0)
		bne.s   loc_0055E8
		move.l  #$FFFE8000,d1
loc_0055E8:
		move.l  d1,$001C(a0)
		move.b  #$20,$0030(a0)
		move.b  #$04,$0001(a0)
		rts
loc_0055FA:
		move.b  #$00,d3
		move.l  #$FFFA0000,d4
		move.w  #$0000,d5
		jmp     (loc_005694).l
