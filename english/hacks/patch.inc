@ Macros for the English patch's resident hacks (english/tools/hacks.py).
@
@ PATCH_BL / PATCH_B / PATCH_WORD record, in section .patch, an instruction
@ of the game to replace: its address, the word that must be there now, and
@ the new instruction (a bl or b to `to`, or the word `new`).  hacks.py
@ checks the old word before it writes anything.  PATCH_OV_BL / PATCH_OV_B /
@ PATCH_OV_WORD do the same in overlay `ov` (its file, at the address it is loaded at).

	.macro PATCH_BL at, was, to
	.pushsection .patch, "a"
	.word \at, \was, \to, 0
	.popsection
	.endm

	.macro PATCH_B at, was, to
	.pushsection .patch, "a"
	.word \at, \was, \to, 1
	.popsection
	.endm

	.macro PATCH_WORD at, was, new
	.pushsection .patch, "a"
	.word \at, \was, \new, 2
	.popsection
	.endm

	.macro PATCH_OV_BL ov, at, was, to
	.pushsection .patch, "a"
	.word \at, \was, \to, 0 | ((\ov + 1) << 8)
	.popsection
	.endm

	.macro PATCH_OV_B ov, at, was, to
	.pushsection .patch, "a"
	.word \at, \was, \to, 1 | ((\ov + 1) << 8)
	.popsection
	.endm

	.macro PATCH_OV_WORD ov, at, was, new
	.pushsection .patch, "a"
	.word \at, \was, \new, 2 | ((\ov + 1) << 8)
	.popsection
	.endm

@ A string written as U+E000 and then an address (low half, high half) stands
@ for the UTF-16 string at that address (english/hacks/strptr.s).
@ STRPTR_RESOLVE replaces \reg by that address when it points at one; it
@ uses ip.
	.macro STRPTR_RESOLVE reg
	ldrh    ip, [\reg]
	cmp     ip, #0xE000
	ldrheq  ip, [\reg, #4]
	ldrheq  \reg, [\reg, #2]
	orreq   \reg, \reg, ip, lsl #16
	.endm
