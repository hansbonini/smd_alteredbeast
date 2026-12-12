; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00700E: 00700E-007098 (confirmed: executed in the CDL runs)

sub_00700E:
		bsr.w   sub_00642E
		beq.s   loc_007018
		subq.b  #$01,d0
		bne.s   loc_007026
loc_007018:
		move.w  #$0000,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcc.s   loc_007058
loc_007026:
		move.l  $0030(a0),$0020(a0)
		move.b  #$02,$0001(a0)
		move.l  #$00000000,$001C(a0)
		andi.l  #$FFF00000,$0014(a0)
		move.b  $0034(a0),$0001(a0)
		cmpi.b  #$01,$0001(a0)
		bne.s   loc_007058
		move.l  #$00000000,$0020(a0)
loc_007058:
		rts
loc_00705A:
		cmpi.b  #$03,$0001(a0)
		beq.s   loc_007096
		bsr.w   sub_00642E
		beq.s   loc_007074
		subq.b  #$01,d0
		bne.s   loc_007096
		move.l  #$00000000,$0020(a0)
loc_007074:
		move.w  #$0000,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcs.s   loc_007096
		move.b  $0001(a0),$0034(a0)
		move.b  #$04,$0001(a0)
		move.l  #$00040000,$001C(a0)
loc_007096:
		rts
