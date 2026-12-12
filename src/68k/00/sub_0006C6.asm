; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0006C6: 0006C6-00075A (confirmed: executed in the CDL runs)

sub_0006C6:
		btst.b  #$04,($B601).w
		bne.s   loc_0006DA
		btst.b  #$05,($B601).w
		bne.w   loc_000728
		rts
loc_0006DA:
		bset.b  #$06,($B601).w
		bset.b  #$00,($B601).w
		bne.s   loc_000728
		bset.b  #$05,($B601).w
		move.b  #$01,d0
		cmpi.b  #$54,$0025(a0)
		beq.s   loc_00071E
		move.b  #$04,d0
		cmpi.b  #$30,$0025(a0)
		beq.s   loc_00071E
		move.b  #$06,d0
		cmpi.b  #$18,$0025(a0)
		beq.s   loc_00071E
		move.b  #$08,d0
		cmpi.b  #$0C,$0025(a0)
		bne.s   loc_000748
loc_00071E:
		move.b  d0,($B600).w
		addi.b  #$10,($B602).w
loc_000728:
		moveq.l #$00,d0
		move.b  ($B600).w,d0
		btst.b  #$00,($B602).w
		beq.s   loc_00073C
		sub.w   d0,$0014(a0)
		bra.s   loc_000740
loc_00073C:
		add.w   d0,$0014(a0)
loc_000740:
		subq.b  #$01,($B602).w
		beq.s   loc_000748
		rts
loc_000748:
		bclr.b  #$04,($B601).w
		bclr.b  #$00,($B601).w
		addq.b  #$02,($B602).w
		rts
