; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_0037AA: 0037AA-00388C (confirmed: executed in the CDL runs)

sub_0037AA:
		move.l  #$00010000,d0
		move.w  ($B190).w,d1
		btst.l  #$0A,d1
		beq.s   loc_0037C0
		bsr.w   sub_003D30
		bra.s   loc_0037CA
loc_0037C0:
		btst.l  #$0B,d1
		beq.s   loc_0037CA
		bsr.w   sub_003DB0
loc_0037CA:
		tst.l   $001C(a0)
		bmi.w   loc_003806
		moveq.l #$F0,d0
		move.w  ($B172).w,d1
		addq.w  #$0006,d1
		moveq.l #$10,d2
		moveq.l #$01,d3
		jsr     sub_00067E(pc)
		bcc.w   loc_003816
		move.w  $0014(a0),d2
		add.w   d1,d2
		andi.w  #$000F,d2
		moveq.l #$06,d7
		sub.w   d2,d7
		bmi.s   loc_003816
		swap    d7
		move.l  d7,$001C(a0)
		bclr.b  #$07,$0025(a0)
		bra.w   loc_0030CC
loc_003806:
		subq.b  #$01,$0032(a0)
		bne.w   loc_003816
		move.l  #$00060000,$001C(a0)
loc_003816:
		rts
loc_003818:
		move.w  ($B190).w,d0
		beq.s   loc_003886
		btst.l  #$08,d0
		beq.s   loc_003836
		cmpi.w  #$00B8,$0014(a0)
		bls.s   loc_003836
		move.l  #$FFFE8000,$001C(a0)
		bra.s   loc_00385E
loc_003836:
		btst.l  #$09,d0
		beq.s   loc_00385E
		jsr     sub_003BFE(pc)
		bcs.w   loc_00385E
		moveq.l #$F0,d0
		move.w  ($B172).w,d1
		moveq.l #$10,d2
		moveq.l #$01,d3
		jsr     sub_00067E(pc)
		bcs.s   loc_00385E
		move.l  #$00018000,$001C(a0)
		bra.s   loc_003864
loc_00385E:
		bclr.b  #$07,$0025(a0)
loc_003864:
		move.w  ($B190).w,d0
		btst.l  #$0A,d0
		beq.s   loc_003876
		bset.b  #$00,$0025(a0)
		bra.s   loc_003882
loc_003876:
		btst.l  #$0B,d0
		beq.s   loc_003886
		bclr.b  #$00,$0025(a0)
loc_003882:
		bsr.w   sub_003D1C
loc_003886:
		moveq.l #$08,d0
		jmp     sub_003CA4(pc)
