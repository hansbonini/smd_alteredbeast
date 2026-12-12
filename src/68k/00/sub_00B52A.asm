; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B52A: 00B52A-00B558 (confirmed: executed in the CDL runs)

sub_00B52A:
		move.w  ($FE14).w,d0
		asl.w   #$02,d0
		movea.l StageTable(pc,d0.w),a5
loc_00B534:
		move.l  (a5)+,d0
		beq.s   loc_00B540
		movea.l d0,a6
		bsr.w   sub_0047B0
		bra.s   loc_00B534
loc_00B540:
		move.l  (a5)+,d7
		beq.s   loc_00B556
		move.l  d7,($00C00004).l
		movea.l (a5)+,a0
		move.l  a5,-(a7)
		jsr     sub_0046F4(pc)
		movea.l (a7)+,a5
		bra.s   loc_00B540
loc_00B556:
		rts
