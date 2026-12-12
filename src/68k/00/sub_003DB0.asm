; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003DB0: 003DB0-003DD2 (confirmed: executed in the CDL runs)

sub_003DB0:
		cmpi.w  #$01A0,$0018(a0)
		bhi.s   loc_003DCE
		movem.l d0,-(a7)
		bsr.w   sub_003BFE
		movem.l (a7)+,d0
		bne.s   loc_003DCA
		or.w    d5,d5
		bne.s   loc_003D8C
loc_003DCA:
		move.l  d0,$0020(a0)
loc_003DCE:
		moveq.l #$01,d0
		rts
