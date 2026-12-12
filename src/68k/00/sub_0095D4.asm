; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0095D4: 0095D4-0096A2 (confirmed: executed in the CDL runs)

sub_0095D4:
		bset.b  #$07,$0002(a0)
		beq.w   loc_009662
		cmpi.b  #$01,$0001(a0)
		beq.s   loc_00961E
		tst.b   $0001(a0)
		beq.s   loc_009640
		cmpi.b  #$02,$0001(a0)
		beq.s   loc_009608
		cmpi.w  #$01B0,$0014(a0)
		bcc.s   loc_0095FE
		rts
loc_0095FE:
		bset.b  #$02,($B612).w
		bra.w   sub_004120
loc_009608:
		subq.b  #$01,$0030(a0)
		bne.s   loc_00961C
		move.l  #$00020000,$001C(a0)
		move.b  #$03,$0001(a0)
loc_00961C:
		rts
loc_00961E:
		bclr.b  #$01,($B612).w
		beq.s   loc_00963E
		move.b  #$02,$0001(a0)
		move.b  #$50,$0030(a0)
		move.b  #$1D,($D024).w
		move.b  #$1D,($D064).w
loc_00963E:
		rts
loc_009640:
		cmpi.w  #$00F0,$0014(a0)
		bcc.s   loc_009660
		move.b  #$01,$0001(a0)
		bsr.w   sub_004CBA
		move.b  #$36,$0000(a6)
		move.l  #$00000000,$001C(a0)
loc_009660:
		rts
loc_009662:
		move.w  #$0198,$0018(a0)
		move.w  #$01B0,$0014(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_05F5F6,$000a(a0)
		move.b  #$04,$0012(a0)
		move.b  #$04,$0011(a0)
		move.b  #$00,$0010(a0)
		move.w  #$0000,$000E(a0)
		move.l  #$FFFE0000,$001C(a0)
		jmp     (sub_00419A).l
