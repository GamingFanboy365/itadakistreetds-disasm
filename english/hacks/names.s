@ Player names in the narrow name labels (English patch only).
@
@ A player's short name (the player's data + 0x164, copied from the
@ character table at 0x020B47E4 + 4) has 4 cells in the Japanese: the labels
@ that show it are 40 pixels wide.  Two changes let the English names fit:
@
@ 1. TextSprite_SetString (0x020535F8) centres a string (flag 0x01) at
@    (width - text width) / 2 from the sprite's left edge.  A string wider
@    than the width it was given got a negative offset and lost its first
@    letters ("Platypunk" became "latypunk"), although the sprite's cell is
@    wider than that width (TextSprite_SelectCell: up to 32, 48 or 64 px).
@    The offset is now never negative: such a string starts at the left edge
@    and runs on into the rest of the cell.
@
@      0x02053684  tst   r4, #1          <- bl TextSprite_AlignClamp
@      0x02053688  asrne r2, r2, #1      <- nop       (10x10 font)
@      0x02053714  tst   r4, #1          <- bl TextSprite_AlignClamp
@      0x02053718  asrne r2, r2, #1      <- nop       (12-pixel font)
@
@ 2. TextSprite_SetPlayerString164 (ov00 0x021DA460) draws the name as a
@    block of 2 x 2 glyphs in two 20-pixel sprites, 2 characters a line
@    (PlayerPlate: the auction and trade plates; WinMoneyPanel; KabuList).
@    It reads the characters itself, so a long name (a marker, strptr.s)
@    showed the marker, and an English name lost all but 4 letters.  A name
@    whose first glyph is a Latin letter (it has a width in Vwf10_Widths) is
@    now split by width instead: one line if it is at most 26 pixels wide,
@    else two, broken where the two lines are closest in width ("Mar" /
@    "io").  Other names take the game's own code.

	.include "patch.inc"
	.arm
	.syntax unified
	.text

	PATCH_BL   0x02053684, 0xE3140001, TextSprite_AlignClamp
	PATCH_WORD 0x02053688, 0x11A020C2, 0xE1A00000
	PATCH_BL   0x02053714, 0xE3140001, TextSprite_AlignClamp
	PATCH_WORD 0x02053718, 0x11A020C2, 0xE1A00000

	@ r2: the room left beside the string, r4: the flags; lr is free
	@ (TextSprite_SetString has pushed it)
TextSprite_AlignClamp:
	tst   r4, #1
	asrne r2, r2, #1
	cmp   r2, #0
	movlt r2, #0
	bx    lr

	PATCH_OV_B 0, 0x021DA460, 0xE92D4070, PlayerName_SetStamp   @ push {r4, r5, r6, lr}

	.equ  ONE_LINE, 26
	.equ  TextSprite_SetString, 0x020535F8

	@ r0: the player, r1 / r2: the text sprites of the first / second line
PlayerName_SetStamp:
	push  {r4, r5, r6, r7, r8, r9, lr}
	sub   sp, sp, #0x24          @ line 1 at sp (9 characters), line 2 at sp + 0x14 (7)
	mov   r4, r0
	mov   r6, r1
	mov   r7, r2
	add   r5, r0, #0x164
	STRPTR_RESOLVE r5
	ldrh  r0, [r5]
	cmp   r0, #0
	beq   .Lgame
	bl    GlyphWidth
	cmp   r0, #0
	beq   .Lgame
	@ r8: the width of the whole name
	mov   r4, r5
	mov   r8, #0
1:	ldrh  r0, [r4], #2
	cmp   r0, #0
	beq   2f
	bl    GlyphAdvance
	add   r8, r8, r0
	b     1b
2:	mov   r4, r5                 @ r4: where line 2 starts
	cmp   r8, #ONE_LINE
	ble   5f
	@ the first break with line 1 at least as wide as line 2 ...
	mov   r9, #0                 @ r9: the width of line 1
	mov   r3, #0
3:	add   r0, r9, r9
	cmp   r0, r8
	bge   4f
	sub   r0, r4, r5
	cmp   r0, #18
	bge   5f
	ldrh  r0, [r4]
	cmp   r0, #0
	beq   5f
	bl    GlyphAdvance
	add   r9, r9, r0
	add   r4, r4, #2
	mov   r3, r0
	b     3b
	@ ... or the one before it, if that leaves the wider line narrower
4:	sub   r0, r9, r3             @ line 1 one character shorter
	sub   r1, r8, r0             @ and line 2 one longer
	cmp   r1, r0
	movlt r1, r0                 @ r1: the wider line then
	cmp   r1, r9
	bge   5f                     @ (now: the wider line is line 1, r9)
	sub   r4, r4, #2
5:	mov   r0, sp
	mov   r1, r5
6:	cmp   r1, r4
	ldrhlo r2, [r1], #2
	strhlo r2, [r0], #2
	blo   6b
	mov   r2, #0
	strh  r2, [r0]
	add   r0, sp, #0x14
	mov   r3, #7
7:	ldrh  r2, [r4], #2
	subs  r3, r3, #1
	movmi r2, #0
	strh  r2, [r0], #2
	cmp   r2, #0
	bne   7b
	mov   r0, r6
	mov   r1, sp
	mov   r2, #0
	bl    TextSprite_SetString
	mov   r0, r7
	add   r1, sp, #0x14
	mov   r2, #0
	bl    TextSprite_SetString
	add   sp, sp, #0x24
	pop   {r4, r5, r6, r7, r8, r9, pc}
.Lgame:
	mov   r0, r4
	mov   r1, r6
	mov   r2, r7
	add   sp, sp, #0x24
	pop   {r4, r5, r6, r7, r8, r9, lr}
	push  {r4, r5, r6, lr}
	b     0x021DA464

	@ r0: a character -> r0: its Vwf10 width, 0 if it has none (not Latin)
GlyphWidth:
	push  {r4, lr}
	bl    Font_Utf16ToGlyph      @ r0: the glyph (code - 0x80)
	sub   r1, r0, #0xa0
	cmp   r1, #105
	ldr   r2, =Vwf10_Widths
	ldrblo r0, [r2, r1]
	movhs r0, #0
	pop   {r4, pc}

	@ r0: a character -> r0: how far TextCanvas_PutGlyph moves the pen for it
GlyphAdvance:
	push  {r4, lr}
	bl    GlyphWidth
	cmp   r0, #0
	moveq r0, #10
	pop   {r4, pc}
	.pool
