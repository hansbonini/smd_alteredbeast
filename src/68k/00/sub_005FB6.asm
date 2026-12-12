; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_005FB6: 005FB6-006076 (confirmed: executed in the CDL runs)

sub_005FB6:
		bset.b  #$07,$0002(a0)
		beq.s   loc_00602A
		tst.b   $0001(a0)
		bne.s   loc_005FDA
		subq.w  #$0001,$0030(a0)
		beq.s   loc_005FCC
		rts
loc_005FCC:
		move.b  #$01,$0001(a0)
		move.w  #$000C,$000E(a0)
		rts
loc_005FDA:
		tst.b   ($E340).w
		beq.s   loc_005FEA
		cmpi.b  #$0A,($E340).w
		bne.w   sub_004120
loc_005FEA:
		subq.w  #$0001,$0032(a0)
		bne.w   sub_00419A
		tst.b   $0034(a0)
		beq.w   sub_004120
		bset.b  #$01,($B15E).w
		move.b  #$19,($D024).w
		move.b  #$19,($D064).w
		bsr.w   sub_004CBA
		move.b  #$34,$0000(a6)
		move.w  #$0000,($B196).w
		lea     (Palette_05F962).l,a6
		jsr     sub_0047B0(pc)
		bra.w   sub_004120
loc_00602A:
		move.b  #$01,$0001(a0)
		move.l  #Anim_040954,$000a(a0)
		move.w  #$0000,$000E(a0)
		move.b  #$03,$0012(a0)
		move.b  #$00,$0001(a0)
		move.b  #$40,$0013(a0)
		bra.w   sub_00419A
loc_006054:
		lea     (Palette_00618E).l,a6
		jsr     sub_0047B0(pc)
		bsr.w   sub_006160
		moveq.l #$B0,d7
		jsr     (sub_004AF2).l
		bset.b  #$02,($B15E).w
		move.b  #$03,$0001(a0)
