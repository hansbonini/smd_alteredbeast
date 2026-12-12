; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00637C: 00637C-00642E (confirmed: executed in the CDL runs)

sub_00637C:
		moveq.l #$01,d0
		move.b  #$02,d7
		move.w  ($D018).w,d4
		move.w  ($D058).w,d5
		btst.b  #$00,($D003).w
		bne.s   loc_0063CC
		cmpi.w  #$0080,d4
		bcs.s   loc_0063CC
		cmpi.w  #$01C0,d4
		bcc.s   loc_0063CC
		btst.b  #$00,($D043).w
		bne.s   loc_0063B2
		cmpi.w  #$0080,d5
		bcs.s   loc_0063B2
		cmpi.w  #$01C0,d5
		bcs.s   loc_0063E6
loc_0063B2:
		sub.w   $0018(a0),d4
		bset.l  #$07,d0
		btst.l  #$0F,d4
		beq.s   loc_0063FA
		bclr.l  #$07,d0
		neg.w   d4
		move.w  #$7FFF,d5
		bra.s   loc_00640E
loc_0063CC:
		btst.b  #$00,($D043).w
		bne.s   loc_00642A
		cmpi.w  #$0080,d5
		bcs.s   loc_00642A
		cmpi.w  #$01C0,d5
		bcc.s   loc_00642A
		move.w  #$7FFF,d4
		bra.s   loc_0063FA
loc_0063E6:
		sub.w   $0018(a0),d4
		bset.l  #$07,d0
		btst.l  #$0F,d4
		beq.s   loc_0063FA
		bclr.l  #$07,d0
		neg.w   d4
loc_0063FA:
		sub.w   $0018(a0),d5
		bset.l  #$07,d7
		btst.l  #$0F,d5
		beq.s   loc_00640E
		bclr.l  #$07,d7
		neg.w   d5
loc_00640E:
		lea     ($D000).w,a1
		cmp.w   d4,d5
		bcc.s   loc_00641E
		move.w  d7,d0
		move.w  d5,d4
		lea     ($D040).w,a1
loc_00641E:
		move.w  d1,d1
		beq.s   loc_006426
		sub.w   d1,d4
		bhi.s   loc_00642A
loc_006426:
		move.l  d0,d0
		rts
loc_00642A:
		moveq.l #$00,d0
		rts
