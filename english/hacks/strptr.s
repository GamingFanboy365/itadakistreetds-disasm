@ Long names in short fixed fields (English patch only).
@
@ A district's name is a 16-byte field of its board's data, copied into the
@ district's record at run time (District_InitFromMapData): seven characters
@ and the terminator.  The board's own name is a 26-byte field (BoardMap_Load).
@ Most English names are longer.  english/tools/strings.py writes such a name
@ in the block at 0x02256FE0 and puts in the field only
@
@     U+E000, address & 0xFFFF, address >> 16, 0
@
@ (4 characters; strings.py keeps the low half from being 0).  Copying the
@ field copies that too.  Every routine that reads the characters of a UTF-16
@ string to draw, insert or measure it is made to follow the address first
@ (STRPTR_RESOLVE, english/hacks/patch.inc).  These are all the callers of
@ Font_Utf16ToGlyph, wcslen, and the %ls conversion of __wpformatter:
@
@   Msg_AppendUtf16String        0x020449C4  mov r6, r0      (string r0)
@   TextCanvas_DrawUtf16Fixed    0x02043508  mov sl, r0      (string r0)
@   TextCanvas_DrawUtf16PropBg0  0x02043640  mov sl, r0      (string r0)
@   TextCanvas_DrawUtf16Prop     0x020436C8  mov sl, r0      (string r0)
@   Text_MeasureWidth            0x0204486C  mov r7, r0      (string r0)
@   wcslen                       0x02028C00  mvn r2, #0      (string r0, leaf)
@   __wpformatter, %ls           0x02028758  ldr r6, [r0, #-4]  (argument)
@
@ (and Vwf10_Measure, english/hacks/vwf10_measure.s).  None of these
@ functions uses ip, so the stubs may.  The first five are called with bl
@ after the function's push, so lr is free to return with; wcslen does not
@ push lr and is entered with b.

	.include "patch.inc"
	.arm
	.syntax unified
	.text

	PATCH_BL 0x020449C4, 0xE1A06000, StrPtr_Msg
StrPtr_Msg:
	STRPTR_RESOLVE r0
	mov     r6, r0
	bx      lr

	PATCH_BL 0x02043508, 0xE1A0A000, StrPtr_Canvas
	PATCH_BL 0x02043640, 0xE1A0A000, StrPtr_Canvas
	PATCH_BL 0x020436C8, 0xE1A0A000, StrPtr_Canvas
StrPtr_Canvas:
	STRPTR_RESOLVE r0
	mov     sl, r0
	bx      lr

	PATCH_BL 0x0204486C, 0xE1A07000, StrPtr_Measure
StrPtr_Measure:
	STRPTR_RESOLVE r0
	mov     r7, r0
	bx      lr

	PATCH_B 0x02028C00, 0xE3E02000, StrPtr_Wcslen
StrPtr_Wcslen:
	STRPTR_RESOLVE r0
	mvn     r2, #0
	b       0x02028C04            @ wcslen's loop

	PATCH_BL 0x02028758, 0xE5106004, StrPtr_FormatLs
StrPtr_FormatLs:
	ldr     r6, [r0, #-4]
	cmp     r6, #0
	bxeq    lr                    @ NULL: __wpformatter prints its default
	STRPTR_RESOLVE r6
	bx      lr

@ A district name's short form (strings.py "<full>|<short>": the marker is
@ U+E000, full-low, full-high, short-low, short-high, 0).  The tables with
@ the least room call these in place of the text routine; they take the
@ short form when there is one and go on to the routine, which follows a
@ marker without one to the full name.  ip is free at a call.
@
@   ov00 0x021F618C  KabuList_DrawDistrictRows    bl TextCanvas_DrawUtf16PropBg0
@   ov00 0x021F2274  Exchange_DrawDistrictShares  bl TextCanvas_DrawUtf16PropBg0
@   ov00 0x021F23C8  Exchange_DrawDistrictShares  bl TextCanvas_DrawUtf16PropBg0
@        (the stock list and the stock exchange: 12-pixel glyphs into the
@        row, from x 2 to the price at x 64)
@   ov00 0x021F4550  InfoMy_SetPlayerValues       bl TextSprite_SetString (77 px)
@   ov00 0x02205E08  EtcAreaSlotPanel_Open        bl TextSprite_SetString (77 px)

	.macro SHORT_NAME reg
	ldrh    ip, [\reg]
	cmp     ip, #0xE000
	bne     1f
	ldrh    ip, [\reg, #8]        @ the short form's high half; 0 when there is none
	cmp     ip, #0
	ldrhne  \reg, [\reg, #6]
	orrne   \reg, \reg, ip, lsl #16
1:
	.endm

	PATCH_OV_BL 0, 0x021F618C, 0xEBF93528, StrPtr_ShortBg
	PATCH_OV_BL 0, 0x021F2274, 0xEBF944EE, StrPtr_ShortBg
	PATCH_OV_BL 0, 0x021F23C8, 0xEBF94499, StrPtr_ShortBg
StrPtr_ShortBg:
	SHORT_NAME r0
	b       0x02043634            @ TextCanvas_DrawUtf16PropBg0

	PATCH_OV_BL 0, 0x021F4550, 0xEBF97C28, StrPtr_ShortSprite
	PATCH_OV_BL 0, 0x02205E08, 0xEBF935FA, StrPtr_ShortSprite
StrPtr_ShortSprite:
	SHORT_NAME r1
	b       0x020535F8            @ TextSprite_SetString
