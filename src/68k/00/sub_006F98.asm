; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006F98: 006F98-00700E (confirmed: executed in the CDL runs)

sub_006F98:
		bsr.w   sub_00419A
		bsr.w   sub_00224C
		subq.b  #$03,d0
		bne.s   loc_006FBE
		move.b  #$00,$0001(a0)
		move.l  #$00000000,$001C(a0)
		move.w  #$0000,$000E(a0)
		move.b  d1,$002A(a0)
		rts
loc_006FBE:
		addi.l  #$00004000,$001C(a0)
		btst.b  #$07,$001D(a0)
		bne.s   loc_00700C
		bsr.w   sub_00642E
		beq.s   loc_006FD8
		subq.b  #$01,d0
		bne.s   loc_006FE6
loc_006FD8:
		move.w  #$0000,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcc.s   loc_00700C
loc_006FE6:
		subq.w  #$0008,$000E(a0)
		move.l  $0030(a0),$0020(a0)
		move.b  #$02,$0001(a0)
		move.l  #$00000000,$001C(a0)
		andi.l  #$FFF00000,$0014(a0)
		bclr.b  #$01,$0002(a0)
loc_00700C:
		rts
