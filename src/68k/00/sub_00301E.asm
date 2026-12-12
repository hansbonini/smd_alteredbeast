; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_00301E: 00301E-00306A (confirmed: executed in the CDL runs)

sub_00301E:
		move.w  #$00FF,$0030(a0)
		move.w  #$FFF6,$002C(a0)
		move.w  $002A(a0),d0
		asl.w   #$02,d0
		move.l  PlayerArtTable(pc,d0.w),$0026(a0)
		cmpi.w  #$000C,d0
		bne.s   loc_003048
		cmpi.w  #$0004,($FE14).w
		bne.s   loc_003048
		move.w  #$001C,d0
loc_003048:
		cmpa.w  #$D040,a0
		beq.s   loc_00305C
		move.b  #$20,$0013(a0)
		movea.l PlayerPaletteTable(pc,d0.w),a6
		jmp     sub_0047B0(pc)
loc_00305C:
		move.b  #$40,$0013(a0)
		movea.l PlayerPaletteTable2(pc,d0.w),a6
		jmp     sub_0047B0(pc)
