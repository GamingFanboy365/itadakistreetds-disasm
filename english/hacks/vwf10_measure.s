@ Width of a 10x10-font string with the variable widths (English patch only).
@
@ TextSprite_SetString (0x020535F8) centres or right-aligns a string (flags
@ 0x01 / 0x10) from its length, as the fixed-width font draws it:
@
@   0x02053644  mov   r0, r5
@   0x02053648  bl    wcslen        <- becomes "bl Vwf10_Measure"
@   0x0205364C  tst   r4, #0x40     <- becomes "mov r1, r0"
@   0x02053650  mov   r1, #0        <- becomes "b 0x02053678"
@   ...                                (r1 = 9 * (len - 1) + 10 with flag 0x40,
@   0x02053678  ldrsh r0, [r6, #0xe]    else 10 * len; r1 is the width)
@
@ With english/hacks/vwf10.s a Latin glyph moves the pen by its own advance,
@ so a centred English name started too far left and lost its first letter.
@ Vwf10_Measure adds up the advances TextCanvas_PutGlyph uses: Vwf10_Widths
@ for the Latin glyphs (when not 0), else 10 px, or 9 px with flag 0x40 (r4,
@ the caller's flags), plus 1 for the last glyph in that mode.  A string with
@ no Latin glyphs measures exactly what the old code computed.
@
@ The vwf10.s hook area has no room left, so this goes in the block a third
@ autoload entry copies to 0x02256FE0 at boot (english/tools/strings.py).
@ english/tools/hacks.py links it there, with Font_Utf16ToGlyph and
@ Vwf10_Widths given as absolute symbols, and writes the three instructions
@ above.  A long name (english/hacks/strptr.s) is followed first.

	.include "patch.inc"
	.arm
	.syntax unified
	.text

	PATCH_BL   0x02053648, 0xEBFF556C, Vwf10_Measure   @ bl wcslen
	PATCH_WORD 0x0205364C, 0xE3140040, 0xE1A01000      @ tst r4, #0x40 -> mov r1, r0
	PATCH_B    0x02053650, 0xE3A01000, 0x02053678      @ mov r1, #0 -> b

	.global Vwf10_Measure
Vwf10_Measure:
	push  {r4, r5, r6, r7, r8, lr}
	mov   r5, r0
	STRPTR_RESOLVE r5
	tst   r4, #0x40
	movne r7, #9              @ r7: advance of a glyph with no entry
	moveq r7, #10
	mov   r6, #0              @ r6: width so far
	ldr   r8, =Vwf10_Widths
1:	ldrh  r0, [r5], #2
	cmp   r0, #0
	beq   2f
	bl    Font_Utf16ToGlyph   @ r0: glyph index (code - 0x80)
	sub   r1, r0, #0xa0
	cmp   r1, #105
	ldrblo r1, [r8, r1]
	movhs r1, #0
	cmp   r1, #0
	moveq r1, r7
	add   r6, r6, r1
	b     1b
2:	cmp   r7, #9
	bne   3f
	cmp   r6, #0
	addne r6, r6, #1
3:	mov   r0, r6
	pop   {r4, r5, r6, r7, r8, pc}
	.pool
