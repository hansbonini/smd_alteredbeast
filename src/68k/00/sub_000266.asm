; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_000266: 000266-0002A0 (confirmed: executed in the CDL runs)

sub_000266:
		btst.b  #$00,$0025(a0)
		beq.s   loc_000272
		addi.w  #$0048,d0
loc_000272:
		lea     (Anim_07DF08).l,a1
		move.l  $00(a1,d0.w),$0006(a0)
		rts
loc_000280:
		clr.b   $0024(a0)
		moveq.l #$00,d0
		bsr.s   sub_000266
		cmpi.w  #$0002,$002A(a0)
		beq.s   loc_000298
		move.b  #$08,$0032(a0)
		rts
loc_000298:
		move.b  #$0A,$0032(a0)
		rts
