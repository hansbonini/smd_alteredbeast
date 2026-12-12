; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0094CC: 0094CC-0095CA (confirmed: executed in the CDL runs)

sub_0094CC:
		bset.b  #$07,$0002(a0)
		beq.w   loc_00957E
		bsr.w   sub_009B6E
		cmpi.b  #$01,$0001(a0)
		beq.s   loc_009532
		bsr.w   sub_00419A
		tst.b   $0001(a0)
		beq.s   loc_00954E
		cmpi.b  #$06,$0010(a0)
		beq.s   loc_0094F6
		rts
loc_0094F6:
		bsr.w   sub_004120
		move.w  ($FE14).w,d0
		andi.w  #$000F,d0
		cmpi.w  #$0004,d0
		beq.s   loc_009528
		bclr.b  #$03,($B605).w
		move.b  #$00,($B612).w
		move.b  #$00,($B613).w
		move.b  #$00,($B622).w
		move.b  #$10,($B140).w
		rts
loc_009528:
		lea     (Palette_009D76).l,a6
		bra.w   sub_0047B0
loc_009532:
		bclr.b  #$02,($B612).w
		beq.s   loc_00954C
		move.w  #$0004,$000E(a0)
		move.b  #$00,$0010(a0)
		move.b  #$02,$0001(a0)
loc_00954C:
		rts
loc_00954E:
		cmpi.b  #$06,$0010(a0)
		bne.s   loc_009574
		move.b  #$01,$0001(a0)
		bsr.w   sub_004CBA
		cmpi.w  #$0004,($FE14).w
		bne.s   loc_009576
		move.b  #$2F,$0000(a6)
		bset.b  #$02,($B612).w
loc_009574:
		rts
loc_009576:
		move.b  #$35,$0000(a6)
		rts
loc_00957E:
		moveq.l #$AA,d7
		bsr.w   sub_004AF2
		move.w  #$0198,$0018(a0)
		moveq.l #$00,d0
		move.w  ($FE14).w,d0
		lsl.w   #$01,d0
		lea     (data_0095CA).l,a1
		adda.l  d0,a1
		move.w  (a1),$0014(a0)
		bset.b  #$00,$0002(a0)
		move.l  #Anim_05F4EA,$000a(a0)
		move.b  #$04,$0012(a0)
		move.b  #$04,$0011(a0)
		move.b  #$00,$0010(a0)
		move.w  #$0000,$000E(a0)
		jmp     (sub_00419A).l
