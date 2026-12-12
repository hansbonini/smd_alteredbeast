; Created by tools.project from project.yaml. This unit is yours: edit it,
; then prove the edit with: python -m tools.project.cli build.

; sub_001A2C: 001A2C-001A62 (traced: reached by the static sweep)

sub_001A2C:
		lea     (Palette_001BC6).l,a6
		tst.b   $002F(a0)
		beq.s   loc_001A4C
		lea     (Palette_001BD6).l,a6
		cmpi.b  #$01,$002F(a0)
		beq.s   loc_001A4C
		lea     (Palette_001BB6).l,a6
loc_001A4C:
		addq.b  #$01,$002F(a0)
		cmpi.b  #$03,$002F(a0)
		bne.s   loc_001A5E
		move.b  #$00,$002F(a0)
loc_001A5E:
		jmp     sub_0047B0(pc)
