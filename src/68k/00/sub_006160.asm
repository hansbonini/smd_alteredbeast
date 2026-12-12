; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_006160: 006160-00618E (confirmed: executed in the CDL runs)

sub_006160:
		bclr.b  #$07,($D003).w
		bclr.b  #$07,($D043).w
		movea.l a0,a1
		lea     ($D100).w,a0
		move.w  #$0048,d5
loc_006176:
		tst.b   $0000(a0)
		beq.s   loc_006182
		jsr     (sub_004120).l
loc_006182:
		lea     $0040(a0),a0
		dbf     d5,loc_006176
		movea.l a1,a0
		rts
