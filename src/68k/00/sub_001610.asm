; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_001610: 001610-0016A4 (traced: reached by the static sweep)

sub_001610:
		bset.b  #$07,$0002(a0)
		beq.w   loc_001792
		jsr     sub_001A2C(pc)
		cmpi.b  #$03,$0001(a0)
		beq.s   sub_0016A4
		btst.b  #$02,($B601).w
		beq.s   loc_001634
		bsr.w   sub_001A62
		bra.s   loc_001638
loc_001634:
		bsr.w   sub_000696
loc_001638:
		cmpi.b  #$03,d0
		beq.w   loc_0016AE
		cmpi.b  #$02,d0
		bne.s   loc_00164C
		bset.b  #$02,($B601).w
loc_00164C:
		btst.b  #$01,($B104).w
		bne.s   loc_001664
		btst.b  #$01,($D003).w
		bne.s   loc_001664
		lea     ($D000).w,a3
		bsr.w   sub_0023B2
loc_001664:
		btst.b  #$02,($B104).w
		bne.s   loc_00167C
		btst.b  #$01,($D043).w
		bne.s   loc_00167C
		lea     ($D040).w,a3
		bsr.w   sub_0023B2
loc_00167C:
		move.b  $0001(a0),d0
		beq.s   loc_0016EA
		btst.b  #$01,($B104).w
		beq.s   loc_001692
		btst.b  #$02,($B104).w
		bne.s   loc_0016A2
loc_001692:
		cmpi.b  #$01,d0
		beq.w   loc_00174E
		cmpi.b  #$02,d0
		beq.w   loc_001788
loc_0016A2:
		rts
