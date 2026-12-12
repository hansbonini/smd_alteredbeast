; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_003A7E: 003A7E-003AC0 (confirmed: executed in the CDL runs)

sub_003A7E:
		move.w  #$0098,$0014(a0)
		clr.l   $001C(a0)
		clr.l   $0020(a0)
		ori.w   #$1D03,$0002(a0)
		move.b  #$1E,$0011(a0)
		move.b  #$a0,$0013(a0)
		lea     (Anim_07DF08+$a0).l,a1
		move.w  #$00A9,$0018(a0)
		cmpa.w  #$D000,a0
		beq.s   loc_003ABC
		move.w  #$0170,$0018(a0)
		lea     (Anim_07DF08+$AA).l,a1
loc_003ABC:
		jmp     loc_0041A6(pc)
