; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00627A: 00627A-0062B0 (confirmed: executed in the CDL runs)

sub_00627A:
		move.l  d1,$000A(a0)
		move.b  d2,$0024(a0)
		subq.b  #$01,d3
		move.b  d3,$0025(a0)
		move.b  #$00,$0010(a0)
		move.w  #$0000,d1
		move.b  $0001(a0),d1
		addq.b  #$01,d1
		lsl.w   #$02,d1
		move.w  d1,$000E(a0)
		move.b  #$00,$0029(a0)
		move.b  #$00,$0001(a0)
		jmp     (sub_00419A).l
