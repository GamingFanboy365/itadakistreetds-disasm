@ Variable widths for the fixed-width 10x10 font (English patch only).
@
@ TextCanvas_PutGlyph (0x02044B14) advances the pen a fixed 10 px after each
@ glyph (9 px when its 4th argument is set):
@
@   0x02044B18  mov   r6, #0xa
@   0x02044B1C  cmp   r3, #0
@   0x02044B20  movne r6, #9
@   0x02044B24  mov   r8, r0        <- becomes "bl Vwf10_Advance"
@
@ Vwf10_Advance does the replaced "mov r8, r0", then, for the Latin glyphs
@ (codes 0x120-0x188, glyph index r1 = 0xA0-0x108), takes the advance from
@ Vwf10_Widths when its entry is not 0.  r6 is the advance; ip and lr are
@ free at this point (lr was pushed on entry and every later call is a bl).
@
@ The code and table are written over the 10x10 font's glyph slots for codes
@ 0x189-0x18E, which are blank (150 zero bytes from 0x020C5B59; the code
@ starts at the next word, 0x020C5B5C).  english/tools/font10.py assembles
@ this file, fills in the table and writes the branch.
@ TextCanvas_BlitGlyph only paints canvas pixels that are still 0, so a
@ glyph drawn less than 10 px after the previous one keeps the previous
@ glyph's pixels: neighbouring letters share their outline column.

	.arm
	.syntax unified
	.text
	.global Vwf10_Advance
Vwf10_Advance:
	mov   r8, r0
	sub   ip, r1, #0xa0
	cmp   ip, #105
	bxhs  lr
	adr   ip, Vwf10_Widths
	add   ip, ip, r1
	ldrb  ip, [ip, #-0xa0]
	cmp   ip, #0
	movne r6, ip
	bx    lr

	.global Vwf10_Widths
Vwf10_Widths:
	.space 105
