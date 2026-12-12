; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_008AE2: 008AE2-008B44 (confirmed: executed in the CDL runs)

sub_008AE2:
		bset.b  #$07,$0002(a0)
		beq.w   loc_008B08
		jsr     (sub_00419A).l
		move.l  ($D020).w,d1
		tst.b   $0001(a0)
		beq.s   loc_008B00
		move.l  ($D060).w,d1
loc_008B00:
		tst.l   d1
		bne.w   sub_004120
		rts
loc_008B08:
		move.l  #Anim_0409CA,$000a(a0)
		move.b  #$04,$0011(a0)
		move.b  #$04,$0012(a0)
		move.b  #$00,$0013(a0)
		move.l  ($D014).w,d1
		move.l  ($D018).w,d2
		tst.b   $0001(a0)
		beq.s   loc_008B38
		move.l  ($D054).w,d1
		move.l  ($D058).w,d2
loc_008B38:
		move.l  d1,$0014(a0)
		move.l  d2,$0018(a0)
		bra.w   sub_00419A
