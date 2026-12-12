; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_002372: 002372-0023B2 (confirmed: executed in the CDL runs)

sub_002372:
		moveq.l #$00,d5
		movea.l a3,a2
		adda.w  #$FF08,a2
		btst.b  #$01,$0002(a3)
		beq.s   sub_0023B2
		moveq.l #$00,d0
		move.b  $0004(a0),d0
		lsl.w   #$03,d0
		lea     data_002676(pc),a5
		adda.l  d0,a5
		move.w  $0018(a0),d0
		add.w   (a5)+,d0
		cmp.w   (a2)+,d0
		bcc.s   sub_0023B2
		add.w   (a5)+,d0
		cmp.w   (a2)+,d0
		bcs.s   sub_0023B2
		move.w  $0014(a0),d0
		add.w   (a5)+,d0
		cmp.w   (a2)+,d0
		bcc.s   sub_0023B2
		add.w   (a5)+,d0
		cmp.w   (a2)+,d0
		bcc.w   loc_0024FA
