; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003D30: 003D30-003D94 (confirmed: executed in the CDL runs)

sub_003D30:
		neg.l   d0
		cmpi.w  #$00A8,$0018(a0)
		bhi.s   loc_003D7A
		move.l  ($B210).w,d0
		neg.l   d0
		btst.b  #$01,$0002(a0)
		bne.s   loc_003D7A
		movem.l d0,-(a7)
		bsr.w   sub_003BFE
		movem.l (a7)+,d0
		bne.s   loc_003D7A
		or.w    d5,d5
		beq.s   loc_003D7A
		bset.b  #$02,$0025(a0)
		movem.l d0,-(a7)
		jsr     (sub_003240).l
		movem.l (a7)+,d0
		move.l  d0,$0020(a0)
		moveq.l #$FF,d0
		ori.b   #$01,ccr
		rts
loc_003D7A:
		movem.l d0,-(a7)
		bsr.w   sub_003BFE
		movem.l (a7)+,d0
		bne.s   loc_003DCA
		or.w    d5,d5
		bne.s   loc_003DCA
loc_003D8C:
		sub.w   d0,d0
		ori.b   #$01,ccr
		rts
