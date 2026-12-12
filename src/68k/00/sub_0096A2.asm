; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0096A2: 0096A2-009758 (confirmed: executed in the CDL runs)

sub_0096A2:
		bset.b  #$07,$0002(a0)
		beq.w   loc_009724
		tst.b   $0001(a0)
		beq.s   loc_0096E6
		cmpi.b  #$01,$0001(a0)
		beq.s   loc_0096CE
		cmpi.w  #$0160,$0014(a0)
		bcs.s   loc_0096CC
		bset.b  #$01,($B612).w
		bra.w   sub_004120
loc_0096CC:
		rts
loc_0096CE:
		subq.w  #$0001,$0036(a0)
		bne.w   sub_00623A
		move.b  #$02,$0001(a0)
		move.l  #$00020000,$001C(a0)
		rts
loc_0096E6:
		cmpi.w  #$00B8,$0014(a0)
		bcc.s   loc_009722
		move.b  #$1B,($D024).w
		move.b  #$1B,($D064).w
		move.b  #$01,$0001(a0)
		move.l  #$FFFE8000,$001C(a0)
		move.l  #$00001000,$0030(a0)
		move.w  #$3030,$0034(a0)
		move.w  #$0080,$0036(a0)
		jsr     (sub_004AB6).l
loc_009722:
		rts
loc_009724:
		move.w  #$0188,$0018(a0)
		move.w  #$0140,$0014(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_05F4C8,$000a(a0)
		move.l  #$FFFEC000,$001C(a0)
		move.b  #$00,$0010(a0)
		move.w  #$0000,$000E(a0)
		jmp     (sub_00419A).l
