; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003788: 003788-0037AA (confirmed: executed in the CDL runs)

sub_003788:
		jsr     sub_003B46(pc)
		btst.b  #$07,$0025(a0)
		beq.w   loc_0030CC
		move.l  #$00018000,d0
		bsr.w   sub_003D26
		lea     (PlayerAnim_0765B6+$C4).l,a1
		jmp     loc_003CA6(pc)
