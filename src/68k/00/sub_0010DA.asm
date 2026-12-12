; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0010DA: 0010DA-001132 (traced: reached by the static sweep)

sub_0010DA:
		bset.b  #$07,$0002(a0)
		beq.w   sub_001336
		cmpi.w  #$01AF,$0018(a0)
		bcc.s   loc_001110
		move.b  #$00,$0032(a0)
		move.l  #$00000000,$0020(a0)
		move.b  #$00,$0001(a0)
		move.b  #$00,$0010(a0)
		move.w  #$01B0,$0018(a0)
		bsr.w   sub_00419A
loc_001110:
		bsr.w   sub_001180
		btst.b  #$02,($B601).w
		beq.s   loc_001120
		bsr.w   sub_001A62
loc_001120:
		lea     (sub_001132).l,a1
		moveq.l #$00,d1
		move.b  $0001(a0),d1
		lsl.w   #$02,d1
		jmp     $00(a1,d1.w)
