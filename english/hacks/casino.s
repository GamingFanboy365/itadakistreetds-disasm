@ The arcade games' message window (English patch only).
@
@ CasinoWin, the window every arcade game types its casinoMsg text into,
@ calls TextCanvas_PutNextChar with gap 0 (CasinoWin_TypeStep), so no blank
@ column goes between two glyphs.  The Japanese glyphs carry their own space;
@ the Latin ones do not, and their letters would touch.  TextBox_DrawNextChar,
@ which types every other message, passes 1 (a column after each glyph but
@ the first of a line); so does the window here now.
@
@   arm9 0x02054EEC  CasinoWin_TypeStep  mov r7, sb  <- mov r7, #1  (r7: the gap)

	.include "patch.inc"

	PATCH_WORD 0x02054EEC, 0xE1A07009, 0xE3A07001

@ The Monster Colosseum's pick list (overlay 23).  Each row is a monster's
@ name in a 96-pixel text sprite at x 40 (ColosseumMonster_Create), its odds
@ in a 40-pixel sprite at x 112 or 113 (" 4.5", " 10.0") and the bettor's
@ name, 40 pixels, at x 160 (ColosseumMonster_DrawPickRow).  The English
@ names are up to 97 pixels ("Liquid metal slime"; the Japanese at most 7
@ characters) and ran into the odds.  The odds move 24 pixels right (their
@ digits now end near x 159) and the bettor's name 8 (x 168 to 208, inside
@ the frame's edge at x 229), so a name may fill its 96 pixels.  (A wider
@ name sprite is not possible: making it 112 pixels garbled the list, the
@ sprites' graphics being laid out for 96.)  A text sprite of type 1 already
@ puts a blank column between two glyphs (Text_MeasureWidth's r1 = 1);
@ TextSprite_InitString's [sp, #4] argument is not a spacing but says the
@ string is already in glyph codes, and must stay 0 for these UTF-16 names.
@
@   ov23 0x02254DA4  ColosseumMonster_DrawPickRow  movlt r7, #0x70   <- movlt r7, #0x88
@   ov23 0x02254DA8  ColosseumMonster_DrawPickRow  movge r7, #0x71   <- movge r7, #0x89
@   ov23 0x02254E84  ColosseumMonster_DrawPickRow  mov r0, #0xa0000  <- mov r0, #0xa8000  (bettor mark)
@   ov23 0x02254EF8  ColosseumMonster_DrawPickRow  mov r0, #0xa0000  <- mov r0, #0xa8000  (bettor name)

	PATCH_OV_WORD 23, 0x02254DA4, 0xB3A07070, 0xB3A07088
	PATCH_OV_WORD 23, 0x02254DA8, 0xA3A07071, 0xA3A07089
	PATCH_OV_WORD 23, 0x02254E84, 0xE3A0080A, 0xE3A0092A
	PATCH_OV_WORD 23, 0x02254EF8, 0xE3A0080A, 0xE3A0092A
