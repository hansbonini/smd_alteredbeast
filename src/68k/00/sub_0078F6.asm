; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0078F6: 0078F6-00792A (confirmed: executed in the CDL runs)

sub_0078F6:
		jsr     (sub_00224C).l
		beq.s   loc_007904
		subq.b  #$03,d0
		beq.w   sub_0079FE
loc_007904:
		subq.b  #$01,$0034(a0)
		bne.w   sub_00419A
		subi.w  #$0010,$000E(a0)
		move.b  #$01,$0001(a0)
		move.b  #$30,$0035(a0)
		neg.l   $0030(a0)
		move.l  $0030(a0),$0020(a0)
		rts
