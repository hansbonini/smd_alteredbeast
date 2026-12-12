; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0062BC: 0062BC-0062DA (confirmed: executed in the CDL runs)

sub_0062BC:
		tst.b   $0026(a0)
		beq.s   loc_0062CC
		subq.b  #$01,($B15D).w
		move.b  #$00,$0026(a0)
loc_0062CC:
		rts
loc_0062CE:
		moveq.l #$00,d1
		move.b  $0001(a0),d1
		lsl.w   #$02,d1
		jmp     $00(a1,d1.w)
