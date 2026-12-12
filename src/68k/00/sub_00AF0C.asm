; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00AF0C: 00AF0C-00AFBA (confirmed: executed in the CDL runs)

sub_00AF0C:
		bsr.w   sub_00B110
		bsr.w   sub_00AFBA
		lea     ($00C00000).l,a5
		move.w  #$8F20,($00C00004).l
		move.w  #$001B,d0
		move.w  ($B214).w,d1
		move.l  #$6C000002,($00C00004).l
loc_00AF34:
		move.w  d1,(a5)
		dbf     d0,loc_00AF34
		move.w  #$000B,d0
		move.w  ($B234).w,d1
		move.l  #$6C020002,($00C00004).l
loc_00AF4C:
		move.w  d1,(a5)
		dbf     d0,loc_00AF4C
		move.w  #$0008,d0
		move.w  ($B254).w,d1
loc_00AF5A:
		move.w  d1,(a5)
		dbf     d0,loc_00AF5A
		move.w  #$0006,d0
		move.w  ($B25C).w,d1
loc_00AF68:
		move.w  d1,(a5)
		dbf     d0,loc_00AF68
		move.b  ($B203).w,d0
		asr.w   #$01,d0
		bcc.s   loc_00AFAC
		move.w  #$8F80,($00C00004).l
		moveq.l #$00,d1
		move.w  ($B260).w,d1
		move.l  #$40000003,d7
		lea     ($F000).w,a6
		swap    d1
		add.l   d1,d7
		move.w  #$001C,d6
		jsr     ($F214).w
		lea     $0038(a6),a6
		addi.l  #$00020000,d7
		move.w  #$001C,d6
		jsr     ($F214).w
loc_00AFAC:
		move.w  #$8F02,($00C00004).l
		clr.b   ($B203).w
		rts
