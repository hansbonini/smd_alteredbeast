; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00C1EC: 00C1EC-00C212 (confirmed: executed in the CDL runs)

sub_00C1EC:
		jsr     sub_00C0EE(pc)
		move.w  (a1),d6
		lea     $0002(a1),a1
		asl.w   #$03,d6
		lea     BeastNames(pc,d6.w),a6
		move.l  #$42B60003,d7
		add.l   d2,d7
		addi.l  #$02000000,d2
		move.w  ($B106).w,d6
		jmp     sub_0047F6(pc)
