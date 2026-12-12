; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0071EA: 0071EA-007240 (confirmed: executed in the CDL runs)

sub_0071EA:
		subq.b  #$01,$0030(a0)
		beq.w   loc_00722A
		bsr.w   sub_00224C
		bne.w   loc_0073CC
		bsr.w   sub_00642E
		beq.s   loc_00720A
		cmpi.b  #$02,d0
		beq.s   loc_00721A
		bra.w   loc_00749C
loc_00720A:
		move.w  #$0000,d0
		move.w  #$0000,d1
		bsr.w   sub_00063A
		bcc.w   loc_00748C
loc_00721A:
		move.w  #$0038,d1
		bsr.w   sub_0062DA
		bne.w   loc_0074C2
		bra.w   sub_00419A
loc_00722A:
		move.b  #$08,$0031(a0)
		move.b  #$02,$0001(a0)
		move.l  #$00000000,$0020(a0)
		rts
