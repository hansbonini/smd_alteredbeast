; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00ABE0: 00ABE0-00AC3E (confirmed: executed in the CDL runs)

sub_00ABE0:
		tst.b   ($B623).w
		bne.w   loc_00AC3C
		moveq.l #$00,d0
		move.b  ($B624).w,d0
		lsl.w   #$02,d0
		lea     (CreditTable).l,a2
		adda.l  d0,a2
		movea.l (a2),a1
		moveq.l #$01,d2
loc_00ABFC:
		cmpi.w  #$FFFF,(a1)
		beq.s   loc_00AC32
		bsr.w   sub_004CBA
		move.w  #$0068,$0014(a6)
		move.w  (a1)+,d0
		beq.s   loc_00AC16
		move.b  #$40,$0013(a6)
loc_00AC16:
		move.w  (a1)+,$0018(a6)
		move.b  #$3A,$0000(a6)
		move.b  (a1)+,$0010(a6)
		move.b  (a1)+,$0030(a6)
		move.b  d2,$0032(a6)
		addq.b  #$01,d2
		bra.w   loc_00ABFC
loc_00AC32:
		move.b  #$01,($B623).w
		addq.b  #$01,($B624).w
loc_00AC3C:
		rts
