; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B074: 00B074-00B0FC (confirmed: executed in the CDL runs)

sub_00B074:
		btst.b  #$07,($B200).w
		bne.s   loc_00B0EA
		moveq.l #$00,d0
		move.b  ($B15D).w,d0
		cmpi.w  #$0004,d0
		bcc.s   loc_00B0EA
		asl.w   #$02,d0
		move.l  data_00B0FC(pc,d0.w),d0
		move.l  d0,($B210).w
		move.w  ($FE14).w,d1
		beq.s   loc_00B0CE
		cmpi.w  #$0003,d1
		beq.s   loc_00B0A4
		bhi.s   loc_00B0B6
		move.l  d0,d1
		asr.l   #$01,d0
loc_00B0A4:
		add.l   d1,d0
		move.l  d0,($B230).w
		move.l  d0,($B250).w
		move.l  d0,($B258).w
		jmp     loc_00C4E2(pc)
loc_00B0B6:
		move.l  d0,d1
		asr.l   #$01,d1
		move.l  d1,($B230).w
		move.l  d1,d2
		add.l   d0,d2
		move.l  d2,($B250).w
		move.l  d2,($B258).w
		jmp     loc_00C4E2(pc)
loc_00B0CE:
		move.l  d0,d1
		asr.l   #$01,d1
		move.l  d1,($B230).w
		move.l  d1,d2
		asr.l   #$01,d1
		add.l   d2,d1
		move.l  d1,($B250).w
		add.l   d0,d2
		move.l  d2,($B258).w
		jmp     loc_00C4E2(pc)
loc_00B0EA:
		clr.l   ($B210).w
		clr.l   ($B230).w
		clr.l   ($B250).w
		clr.l   ($B258).w
		rts
