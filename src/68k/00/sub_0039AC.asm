; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0039AC: 0039AC-003A10 (confirmed: executed in the CDL runs)

sub_0039AC:
		subq.b  #$01,$0036(a0)
		bne.s   loc_0039F0
		move.b  #$07,$0036(a0)
		tst.b   $0035(a0)
		beq.s   loc_0039F0
		subq.b  #$01,$0035(a0)
		jsr     sub_004CBA(pc)
		move.b  #$08,(a6)
		move.w  $0014(a0),d0
		subi.w  #$0028,d0
		move.w  d0,$0014(a6)
		move.w  $0018(a0),$0018(a6)
		move.b  #$01,$0001(a6)
		clr.b   $002A(a6)
		cmpa.w  #$D000,a0
		beq.s   loc_0039F0
		addq.b  #$01,$002A(a6)
loc_0039F0:
		tst.b   $0032(a0)
		beq.s   loc_003A00
		subq.b  #$01,$0032(a0)
		moveq.l #$44,d0
		jmp     sub_003CD8(pc)
loc_003A00:
		lea     (PlayerAnim_06D62C+$280).l,a1
		move.b  (a1)+,$002F(a0)
		move.l  a1,$0006(a0)
		rts
