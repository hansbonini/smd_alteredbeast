; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00BE12: 00BE12-00BED2 (confirmed: executed in the CDL runs)

sub_00BE12:
		bset.b  #$07,($B141).w
		beq.w   sub_00BF2A
		btst.b  #$00,($B145).w
		beq.s   loc_00BE32
		subq.w  #$0001,($B192).w
		bpl.s   loc_00BE4A
		move.w  #$0038,($B192).w
		bra.s   loc_00BE4A
loc_00BE32:
		btst.b  #$01,($B145).w
		beq.s   loc_00BE4A
		addq.w  #$0001,($B192).w
		cmpi.w  #$0038,($B192).w
		bls.s   loc_00BE4A
		clr.w   ($B192).w
loc_00BE4A:
		move.w  ($B192).w,d6
		addi.w  #$0081,d6
		cmpi.w  #$0089,d6
		bls.s   loc_00BE66
		addi.w  #$0016,d6
		cmpi.w  #$00C2,d6
		bls.s   loc_00BE66
		addi.w  #$001D,d6
loc_00BE66:
		jsr     sub_004B42(pc)
		move.l  #$46260003,($00C00004).l
		move.l  d7,($00C00000).l
		btst.b  #$05,($B145).w
		beq.s   loc_00BEC2
		move.w  d6,d7
		cmpi.w  #$00E1,d7
		bls.s   loc_00BE9E
		subi.w  #$00E2,d6
		asl.w   #$03,d6
		move.l  SpeechTable(pc,d6.w),d7
		movea.l SpeechTable+$4(pc,d6.w),a1
		jsr     (a1)
		jmp     sub_00A81A(pc)
loc_00BE9E:
		tst.w   ($FE1A).w
		beq.s   loc_00BEAE
		move.w  d7,-(a7)
		jsr     (sub_00491C).l
		move.w  (a7)+,d7
loc_00BEAE:
		jsr     sub_0048C0(pc)
		jsr     sub_004AC6(pc)
		move.l  #$80000000,($FE20).w
loc_00BEBE:
		jmp     sub_00A81A(pc)
loc_00BEC2:
		btst.b  #$07,($B145).w
		beq.s   loc_00BEBE
loc_00BECA:
		move.b  #$04,($B140).w
		rts
