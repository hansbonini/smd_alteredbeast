; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002FDE: 002FDE-00301E (confirmed: executed in the CDL runs)

sub_002FDE:
		move.w  #$000E,($B09C).w
		bset.b  #$00,($B14A).w
		bset.b  #$05,($B15C).w
		move.w  #$00C0,$0018(a0)
		cmpa.w  #$D000,a0
		beq.s   loc_003008
		bset.b  #$06,($B15C).w
		move.w  #$0170,$0018(a0)
loc_003008:
		move.w  #$0132,$0014(a0)
		bclr.b  #$07,($B200).w
		move.b  #$01,$0024(a0)
		bsr.w   sub_00315C
