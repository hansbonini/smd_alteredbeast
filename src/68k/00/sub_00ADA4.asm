; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00ADA4: 00ADA4-00AE6A (confirmed: executed in the CDL runs)

sub_00ADA4:
		ori.w   #$0700,sr
		bsr.w   sub_0046E4
		cmpi.b  #$94,($B141).w
		beq.s   loc_00ADB8
		jsr     sub_0048F2(pc)
loc_00ADB8:
		bsr.w   sub_00A86E
		btst.b  #$07,($B104).w
		bne.s   loc_00ADE2
		move.w  ($FE14).w,d0
		beq.s   loc_00ADCE
		move.w  d0,($FE16).w
loc_00ADCE:
		clr.b   ($B621).w
		lea     ($FE08).w,a0
		move.w  ($FE14).w,d0
		add.w   d0,d0
		move.w  $00(a0,d0.w),($B174).w
loc_00ADE2:
		move.l  #$7E000002,d7
		move.w  #$003F,d6
		lea     (Tiles_07FD68).l,a6
		bsr.w   sub_004656
		move.w  #$003F,d6
		lea     (Tiles_07FBE8).l,a6
loc_00AE00:
		move.w  (a6)+,($00C00000).l
		dbf     d6,loc_00AE00
		move.w  #$003F,d6
		lea     (Tiles_07FD68).l,a6
loc_00AE14:
		move.w  (a6)+,($00C00000).l
		dbf     d6,loc_00AE14
		move.w  #$003F,d6
		lea     (Tiles_07FBE8).l,a6
loc_00AE28:
		move.w  (a6)+,($00C00000).l
		dbf     d6,loc_00AE28
		move.w  #$A7D0,($B108).w
		move.l  #$7A000003,($00C00004).l
		lea     (Segard_07F8B6).l,a0
		bsr.w   sub_0046F4
		jsr     sub_00B492(pc)
		jsr     sub_00B348(pc)
		bsr.w   sub_00B420
		jsr     sub_004CDE(pc)
		clr.b   ($B15D).w
		clr.w   ($B15E).w
		bsr.s   sub_00AE6A
		jmp     sub_00A81A(pc)
