; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0081CE: 0081CE-00820A (confirmed: executed in the CDL runs)

sub_0081CE:
		tst.b   $002B(a0)
		bne.s   loc_0081DE
		jsr     (sub_00224C).l
		bne.s   loc_0081EC
		rts
loc_0081DE:
		move.b  #$20,$0030(a0)
		move.b  #$02,$0001(a0)
		rts
loc_0081EC:
		cmpi.b  #$03,d0
		beq.w   sub_00823C
		cmpi.b  #$02,d0
		beq.s   loc_008202
		bclr.b  #$05,$0002(a1)
		rts
loc_008202:
		move.b  #$00,$0024(a0)
		bra.s   loc_0081DE
