; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B110: 00B110-00B1F8 (confirmed: executed in the CDL runs)

sub_00B110:
		btst.b  #$06,($B104).w
		bne.w   loc_00B1F2
		lea     ($00C00000).l,a5
		bclr.b  #$00,($B15C).w
		beq.s   loc_00B15A
		lea     ($B122).w,a6
		move.l  #$70840002,d7
		jsr     sub_004BB4(pc)
		lea     ($FE00).w,a6
		move.l  #$709E0002,d7
		jsr     sub_004BB4(pc)
		btst.b  #$00,($B104).w
		beq.s   loc_00B15A
		lea     ($B128).w,a6
		move.l  #$70BC0002,d7
		jsr     sub_004BB4(pc)
loc_00B15A:
		bclr.b  #$01,($B15C).w
		beq.s   loc_00B174
		move.w  ($D02A).w,d0
		move.l  #$7E000002,($00C00004).l
		bsr.w   sub_00B1F8
loc_00B174:
		bclr.b  #$02,($B15C).w
		beq.s   loc_00B18C
		move.w  ($D06A).w,d0
		move.l  #$7F000002,($00C00004).l
		bsr.s   sub_00B1F8
loc_00B18C:
		bclr.b  #$03,($B15C).w
		beq.s   loc_00B1AA
		lea     data_00B2B8(pc),a0
		moveq.l #$00,d0
		btst.b  #$01,($B104).w
		bne.s   loc_00B1A6
		move.b  ($CF10).w,d0
loc_00B1A6:
		bsr.w   sub_00B230
loc_00B1AA:
		bclr.b  #$04,($B15C).w
		beq.s   loc_00B1C6
		lea     data_00B2C6(pc),a0
		moveq.l #$00,d0
		btst.b  #$02,($B104).w
		bne.s   loc_00B1A6
		move.b  ($CF50).w,d0
		bsr.s   sub_00B230
loc_00B1C6:
		bclr.b  #$05,($B15C).w
		beq.s   loc_00B1DC
		moveq.l #$00,d0
		move.b  ($B120).w,d0
		move.l  #$7EC00002,d7
		bsr.s   sub_00B214
loc_00B1DC:
		bclr.b  #$06,($B15C).w
		beq.s   loc_00B1F2
		moveq.l #$00,d0
		move.b  ($B126).w,d0
		move.l  #$7FC00002,d7
		bsr.s   sub_00B214
loc_00B1F2:
		bsr.w   sub_00B2D4
		rts
