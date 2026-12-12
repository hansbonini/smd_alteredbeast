; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00B492: 00B492-00B52A (confirmed: executed in the CDL runs)

sub_00B492:
		bsr.w   sub_00B52A
		move.w  (a5)+,($B170).w
		move.w  (a5)+,d0
		move.w  d0,($B172).w
		addq.w  #$0002,d0
		move.w  d0,($B172).w
		move.l  (a5)+,($B168).w
		movea.l (a5)+,a0
		move.l  a5,-(a7)
		jsr     sub_00475C(pc)
		lea     (Segard_04AAEE).l,a0
		lea     ($00FF6CC0).l,a4
		jsr     sub_004762(pc)
		lea     (Segard_05F682).l,a0
		lea     ($00FF7340).l,a4
		jsr     sub_004762(pc)
		lea     (Segard_05F980).l,a0
		lea     ($00FF7900).l,a4
		jsr     sub_004762(pc)
		lea     (Segard_04B00A).l,a0
		lea     ($00FF7F80).l,a4
		jsr     sub_004762(pc)
		movea.l (a7)+,a5
		move.l  (a5)+,($B16C).w
		movea.l (a5)+,a0
		jsr     sub_00B46E(pc)
		movea.l (a5)+,a1
		move.l  a5,-(a7)
		jsr     sub_00C3DE(pc)
		movea.l (a7)+,a5
		move.w  (a5),d7
		cmpi.w  #$0084,d7
		bne.s   loc_00B51A
		tst.w   ($FE04).w
		beq.s   loc_00B51A
		move.w  #$0085,d7
loc_00B51A:
		cmpi.b  #$94,($B141).w
		beq.s   loc_00B528
		jmp     (sub_004AC6).l
loc_00B528:
		rts
