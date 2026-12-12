; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00394E: 00394E-0039AC (confirmed: executed in the CDL runs)

sub_00394E:
		move.b  #$2D,$0032(a0)
		move.b  #$1C,$0024(a0)
		move.w  $002A(a0),d0
		cmpi.w  #$0003,d0
		bls.s   loc_003968
		move.w  #$0003,d0
loc_003968:
		move.b  d0,$0035(a0)
		move.b  #$05,$0036(a0)
		jsr     sub_004CBA(pc)
		move.b  #$1F,(a6)
		clr.w   $002A(a0)
		cmpa.w  #$D040,a0
		beq.s   loc_003996
		clr.b   $0001(a6)
		move.b  -$00F0(a0),($B121).w
		bset.b  #$01,($B15C).w
		bra.s   loc_0039A8
loc_003996:
		move.b  #$01,$0001(a6)
		move.b  -$00F0(a0),($B127).w
		bset.b  #$02,($B15C).w
loc_0039A8:
		jsr     sub_00301E(pc)
