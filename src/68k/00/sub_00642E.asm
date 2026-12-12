; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00642E: 00642E-00645E (confirmed: executed in the CDL runs)

sub_00642E:
		movea.w #$D100,a1
		moveq.l #$0A,d7
loc_006434:
		movem.l d7,-(a7)
		tst.b   $0028(a1)
		beq.s   loc_006444
		bsr.w   sub_00645E
		bne.s   loc_006456
loc_006444:
		lea     $0040(a1),a1
		movem.l (a7)+,d7
		dbf     d7,loc_006434
		move.b  #$00,d0
		rts
loc_006456:
		movem.l (a7)+,d7
		move.b  d0,d0
		rts
