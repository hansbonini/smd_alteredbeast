; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_000696: 000696-0006C6 (confirmed: executed in the CDL runs)

sub_000696:
		btst.b  #$00,($B615).w
		beq.w   sub_00224C
		bset.b  #$01,($B615).w
		bne.s   loc_0006AE
		move.b  #$10,($B614).w
loc_0006AE:
		subq.b  #$01,($B614).w
		beq.s   loc_0006BA
		move.b  #$00,d0
		rts
loc_0006BA:
		move.b  #$00,($B615).w
		move.b  #$00,d0
		rts
