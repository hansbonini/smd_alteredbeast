; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00BFCC: 00BFCC-00C068 (confirmed: executed in the CDL runs)

sub_00BFCC:
		moveq.l #$FF,d1
loc_00BFCE:
		move.w  ($B192).w,d2
		bne.s   loc_00BFEC
		lea     ($FE16).w,a0
		add.w   d1,(a0)
		bmi.s   loc_00BFE6
		cmpi.w  #$0004,(a0)
		bls.s   loc_00C00A
		clr.w   (a0)
		rts
loc_00BFE6:
		move.w  #$0004,(a0)
		rts
loc_00BFEC:
		subq.w  #$0002,d2
		bmi.s   loc_00C00C
		beq.s   loc_00C024
		lea     ($FE06).w,a0
		add.b   d1,(a0)
		beq.s   loc_00C006
		cmpi.b  #$05,(a0)
		bls.s   loc_00C00A
		move.b  #$01,(a0)
		rts
loc_00C006:
		move.b  #$05,(a0)
loc_00C00A:
		rts
loc_00C00C:
		lea     ($FE04).w,a0
		add.w   d1,(a0)
		bmi.s   loc_00C01E
		cmpi.w  #$0002,(a0)
		bls.s   loc_00C00A
		clr.w   (a0)
		rts
loc_00C01E:
		move.w  #$0002,(a0)
		rts
loc_00C024:
		lea     ($FE07).w,a0
		asl.w   #$02,d1
		add.b   d1,(a0)
		beq.s   loc_00C03A
		cmpi.b  #$14,(a0)
		bls.s   loc_00C00A
		move.b  #$04,(a0)
		rts
loc_00C03A:
		move.b  #$14,(a0)
		rts
loc_00C040:
		bsr.w   sub_00BF3E
		move.w  #$A7D0,($B108).w
		move.l  #$7A000003,($00C00004).l
		lea     (Segard_07F8B6).l,a0
		bsr.w   sub_0046F4
		bsr.w   sub_0046DC
		andi.w  #$F8FF,sr
		rts
