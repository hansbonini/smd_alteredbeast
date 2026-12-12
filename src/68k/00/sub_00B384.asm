; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B384: 00B384-00B420 (confirmed: executed in the CDL runs)

sub_00B384:
		ori.w   #$0700,sr
		jsr     sub_0046E4(pc)
		move.l  #$60000003,d7
		move.w  #$0700,d6
		lea     ($00FF1000).l,a6
		jsr     ($F214).w
		move.l  #$40000003,d7
		move.w  #$0700,d6
		lea     ($00FF0000).l,a6
		jsr     ($F214).w
		bsr.w   sub_00B52A
		cmpi.b  #$01,($B15F).w
		bne.s   loc_00B3C4
		bsr.w   sub_00B058
loc_00B3C4:
		cmpi.b  #$02,($B15F).w
		bne.s   loc_00B3D4
		bsr.w   sub_00B058
		bsr.w   sub_00B036
loc_00B3D4:
		cmpi.b  #$03,($B15F).w
		bne.s   loc_00B3E0
		bsr.w   sub_00AFEC
loc_00B3E0:
		movea.w ($B176).w,a0
		tst.b   (a0)
		beq.s   loc_00B3EE
		jsr     (sub_004120).l
loc_00B3EE:
		bsr.w   sub_00B420
		lea     ($D000).w,a0
		tst.b   (a0)
		beq.s   loc_00B400
		jsr     (sub_00301E).l
loc_00B400:
		lea     ($D040).w,a0
		tst.b   (a0)
		beq.s   loc_00B40E
		jsr     (sub_00301E).l
loc_00B40E:
		jsr     sub_004386(pc)
		jsr     sub_00A81A(pc)
		move.w  #$8888,($B140).w
		bsr.w   sub_00AF0C
