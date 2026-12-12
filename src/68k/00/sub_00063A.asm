; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00063A: 00063A-00067E (confirmed: executed in the CDL runs)

sub_00063A:
		lea     ($00FF2000).l,a1
		add.w   $0018(a0),d0
		add.w   ($B218).w,d0
		subi.w  #$0020,d0
		andi.w  #$03F0,d0
		asr.w   #$04,d0
		add.w   $0014(a0),d1
		subi.w  #$0080,d1
		cmpi.w  #$00CF,d1
		bhi.s   loc_00067A
		btst.l  #$03,d1
		bne.s   loc_00067A
		andi.w  #$00F0,d1
		asl.w   #$02,d1
		add.w   d0,d1
		lea     $00(a1,d1.w),a1
		move.b  ($B170).w,d0
		cmp.b   (a1),d0
		rts
loc_00067A:
		or.w    d0,d0
		rts
