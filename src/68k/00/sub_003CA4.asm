; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003CA4: 003CA4-003CD8 (confirmed: executed in the CDL runs)

sub_003CA4:
		bsr.s   sub_003CE4
loc_003CA6:
		subq.b  #$01,$0012(a0)
		bne.s   loc_003CC2
		move.b  $0001(a1),$0012(a0)
		addq.b  #$01,$0010(a0)
		move.b  $0010(a0),d0
		cmp.b   (a1),d0
		bcs.s   loc_003CC2
		clr.b   $0010(a0)
loc_003CC2:
		moveq.l #$00,d0
		move.b  $0010(a0),d0
		asl.w   #$02,d0
		movea.l $02(a1,d0.w),a1
		move.b  (a1)+,$002F(a0)
		move.l  a1,$0006(a0)
		rts
