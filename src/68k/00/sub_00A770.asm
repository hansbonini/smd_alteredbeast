; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00A770: 00A770-00A7E8 (confirmed: executed in the CDL runs)

sub_00A770:
		movem.l d0-d7/a0-a6,-(a7)
		tst.w   ($B198).w
		beq.s   loc_00A782
		move.w  #$9202,($00C00004).l
loc_00A782:
		btst.b  #$00,($B154).w
		beq.s   loc_00A7AA
		jsr     (sub_003F58).l
		move.l  #$94019340,d0
		move.l  #$96DC9500,d1
		move.w  #$977F,d2
		move.l  #$00826800,d3
		jsr     ($F200).w
loc_00A7AA:
		bsr.w   sub_0047CC
		cmpi.b  #$88,($B141).w
		bne.s   loc_00A7BC
		tst.b   ($B154).w
		beq.s   loc_00A7C0
loc_00A7BC:
		bsr.w   sub_00483A
loc_00A7C0:
		btst.b  #$01,($B154).w
		beq.s   loc_00A7DA
		move.b  ($B141).w,d0
		btst.l  #$07,d0
		beq.s   loc_00A7DA
		andi.w  #$003C,d0
		jsr     sub_00A7EA(pc,d0.w)
loc_00A7DA:
		clr.b   ($B154).w
		jsr     (sub_00499A).l
		movem.l (a7)+,d0-d7/a0-a6
