; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0036D6: 0036D6-003726 (confirmed: executed in the CDL runs)

sub_0036D6:
		subq.b  #$01,$0032(a0)
		bne.s   loc_003720
		move.b  #$28,$0032(a0)
		move.b  #$0C,$0024(a0)
		cmpi.w  #$0002,$002A(a0)
		bne.s   loc_003714
		move.w  ($B174).w,d0
		add.w   d0,$002A(a0)
		move.b  #$0C,($B140).w
		cmpa.w  ($D040).w,a0
		beq.s   loc_00370C
		bset.b  #$01,($B15C).w
		bra.s   loc_003718
loc_00370C:
		bset.b  #$02,($B15C).w
		bra.s   loc_003718
loc_003714:
		jsr     sub_004A74(pc)
loc_003718:
		addq.w  #$0001,$002A(a0)
		jsr     sub_00301E(pc)
loc_003720:
		moveq.l #$04,d0
		jmp     sub_003CD8(pc)
