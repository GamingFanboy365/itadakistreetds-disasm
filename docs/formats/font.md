# Message font

The dialogue/menu font is **not** a file: it is static ARM9 data. There are
two renderings of the same 743 glyphs (text codes `0x0080`–`0x0366`), and both
use the same code numbers and `config/charmap.txt`.

`Font_Init` (`func_02042F78`) fills a pointer table at `0x0219F90C`:

| Offset | Value | Contents |
|---|---|---|
| +0x00 | `0x020C4180` | `gFontGlyphs10x10`: fixed-width font |
| +0x04 | `0x020C8A10` | `gFontGlyphs12`: variable-width font |
| +0x08 | `0x020C3940` | `gFontDigitsTiny`: 5×6 digits, read by `TextSprite_LoadTinyDigit` |
| +0x0C | `0x020C3A80` | `gFontNumbers7`: 7-pixel number glyphs |
| +0x10 | `0x020C3E00` | `gFontNumbers8`: 8-pixel number glyphs |

## Number fonts

The three tables after the two main pointers are plain 8×16 4bpp tiles
(64 bytes each, row = 4 bytes, low nibble first).

* `gFontNumbers7` / `gFontNumbers8`: 14 tiles each, glyph rows 6–15:
  `0`–`9`, `-` (10), `+` (11), `G` (12, the gold sign), `.` (13). Drawn by
  `TextCanvas_BlitNumGlyph7` (`func_020452E4`, 7 columns from `+0x18` of the
  tile) and `TextCanvas_BlitNumGlyph8` (`func_020451A0`, 8 columns; its
  mode 2 draws a 2-pixel blank instead).
* `gFontDigitsTiny`: 5 tiles holding 5×6 digits two to a tile (0 above 1,
  2 above 3 …). `TextSprite_LoadTinyDigit` (0x02044830) reads it
  through the font table: it copies the 32-byte half tile at index × 32
  (one digit) to main (`0x06400000`) or sub (`0x06600000`) OBJ VRAM at
  the sprite's `+0x2C` offset.

`TextCanvas_DrawNumber8` (`func_020438D0`) and `TextCanvas_DrawNumber7`
(`func_02043AD8`) print a number. The first argument is
`flags | (digits << 16)`, the second the signed value. `Num_ToDecimalDigits`
(`func_02032F00`) splits the value with the hardware divider (all 9s if it
does not fit). Then the flags apply:

| Flag | Effect |
|---|---|
| `0x0001` | suppressed leading zeros take 4 px instead of 8 |
| `0x0200` | put `-` or `+` in front of the first non-zero digit |
| `0x0400` | print every position as `-` |
| `0x2000` | drop the first position, put `.` before the last digit |
| `0x4000` | drop the first position, append `G` |
| `0x8000` | do not suppress leading zeros |

## Fixed-width 10×10 font (`gFontGlyphs10x10`)

* 743 glyphs, 25 bytes each = 10×10 pixels, 2 bpp, row-major, MSB-first
  (4 pixels per byte). Colour 0 = background.
* Drawn by `TextCanvas_BlitGlyph` (`func_02044EF0`, glyph blit into 8×16 4bpp
  tile columns) from `TextCanvas_PutGlyph` (`func_02044B14`), which advances the
  pen a **fixed 10 px** (9 px when its 4th argument is set).
* Its only string drawers, `TextCanvas_DrawUtf16Fixed` (UTF-16) and `TextCanvas_DrawCodesFixed` (text
  codes), are called from `TextSprite_RenderFixedWide` / `TextSprite_RenderFixed`. Those clear a
  0x180-byte buffer, draw into it and copy the result to OBJ VRAM (`0x06400000`
  main / `0x06600000` sub). So this font is used for text drawn into sprites.
  The English patch gives its Latin glyphs their own advance
  (`english/hacks/vwf10.s`).

## Variable-width 12-pixel font (`gFontGlyphs12`, `gFontGlyphWidths`)

* Glyph `g` (= code − 0x80) is a 30-byte slot at `0x020C8A10 + 30·g`.
* Its width in pixels is the byte `gFontGlyphWidths[g]` (`0x020B75B0`, 743
  bytes). Only four widths occur:

  | Width | Codes |
  |---|---|
  | 8 | `0x080`–`0x14A` (kana, A–Z, symbols, digits, full-width space), most punctuation, a–z, the `Wi-Fi` glyphs `0x315`–`0x317` |
  | 4 | `0x14B` (half-width space), `0x150`–`0x151` (。、) |
  | 2 | `0x16E` (blank: a 2-pixel spacer, used in front of text to centre it) |
  | 10 | everything else (kanji, `…`, ligatures, dice …) |

* Pixels are 2 bpp, MSB-first, packed **continuously** at `width` pixels per
  row for 12 rows (so a width-8 glyph uses 24 of its 30 bytes). Value 3 is
  the background colour; 1 and 2 are the letter and its shadow.
* `TextCanvas_BlitGlyphProp` (`func_02045038`, `(glyph, canvas)`) draws a glyph
  into the canvas' 16-pixel-tall tile column, filling the rows outside the
  12-pixel band with background, and returns the glyph's width.
* `TextCanvas_PutGlyphProp` (`func_02044C44`, `(canvas, glyph, gap)`) adds one
  blank column first when `gap` is set, calls the blit, advances the pen by
  the width and flushes finished 8-pixel tile columns. It returns
  `gap + width`.
* `TextCanvas_PutNextChar` (`func_02043874`, `(text, canvas, gap, &x)`) draws one
  text code with it, adds the advance to `*x` and returns a pointer to the next code.
  `TextBox_DrawNextChar` calls it with the window's current
  text pointer (`+0x14C`) and pen (`+0x144`). **Message windows therefore
  already draw proportionally**; the gap flag comes from the window's `+0x0C`.
* `Text_MeasureWidth` (`func_02044864`, `(text, gap, is_text_codes)`) returns the
  widest line in pixels using the same table (control codes `0x48`/`0x4A`, or
  `0x07` in UTF-16 mode, count 8 px). `Text_CountLines` (`func_02044960`)
  counts lines (newline is `0x01` in text codes, `0x0A` in UTF-16).

Consequence for an English patch: Latin letters (`0x120`–`0x139`,
`0x16F`–`0x188`) are all 8 px wide in the table and drawn 8 px wide in the
font. Proportional Latin text in message windows needs only new glyph pixels
and new width bytes, not a new renderer. Text drawn into sprites still goes
through the fixed 10-pixel renderer.
`english/font/latin12.txt` and `english/tools/font12.py` do this for the
English patch.

Layout (`tools/font.py png build/extract/arm9.bin out.png` renders it):

| Codes | Contents |
|---|---|
| 0x080–0x0CF | hiragana (gojūon order, then voiced, semi-voiced, small kana) |
| 0x0D0–0x11F | katakana (same order) |
| 0x120–0x139 | A–Z |
| 0x13A–0x13F | @ ▶ 「 」 ※ ♪ |
| 0x140–0x149 | 0–9 |
| 0x14A | full-width space |
| 0x14C–0x16D | punctuation / symbols (= ( ) ▼ 。 、 ー ～ ！ ？ ％ ・ ＋ － G(gold) ／ × ［ ］ … ゛ ゜ , . ＿ ÷ ＆ ￥ ＜ ＞ ” ’ ： ；) |
| 0x16F–0x188 | a–z (already present!) |
| 0x18F–0x366 | kanji, a few kana ligatures (0x271–0x278), Wi-Fi, Roman numerals I–VIII (0x320–0x327), dice faces (0x35B–0x360) |

The code→character table is `config/charmap.txt` (entries marked `?` are not yet
confirmed). Codes `0x189`–`0x18E` (術 星 月 皇 吊 審) are blank in the 10×10
font but present in the 12-pixel font.

The 12-pixel glyphs are big enough to read reliably, and were used to check the
whole charmap (glyph sheet vs. charmap, every code). Kanji codes are assigned in
order of first use, so neighbouring codes often form words (`価格`, `競売`,
`鉱山`, `獲得`); this was used as a second check for codes no message uses.
`0x318`–`0x31A` are two-kana ligatures (`コネ クシ ョン` for "Wi-Fiコネクション").
`0x271`–`0x278` are four pairs that each squeeze three small kana into two
cells: りゅう, んじゃ, イージ, キャサ. Only character names use them, through the
UTF-16 stand-ins below (see [unused_content.md](../unused_content.md)).

### UTF-16 → glyph (`Font_Utf16ToGlyph`)

Strings built at run time from UTF-16 (`Msg_AppendUtf16String`: player and
character names, map, district and shop names) are converted one code unit
at a time by `Font_Utf16ToGlyph`. It returns a glyph index (code − 0x80); anything
it does not know gives index 0xD9 (code 0x159), the glyph `-` also maps to.
Running the function on all 65,536 inputs reaches 740 other glyphs. They
agree with the charmap except where the font has something else in the slot:

| codes | font glyph | UTF-16 the function maps there |
|---|---|---|
| 0x14F, 0x15F | ▼, … | 凹 U+51F9, 凸 U+51F8 |
| 0x271–0x278 | kana pairs (りゅう, んじゃ, イージ, キャサ) | 薔 薇 躊 躇 麒 麟 檸 檬 (U+8594 U+8587 U+8E8A U+8E87 U+9E92 U+9E9F U+6AB8 U+6AAC) |
| 0x315–0x31A | `W i- Fi コネ クシ ョン` | 歪 腐 曖 縁 故 繋 (U+6B6A U+8150 U+66D6 U+7E01 U+6545 U+7E4B) |
| 0x35B–0x360 | dice faces 1–6 | α β γ ω σ δ |

So a run-time string containing one of those characters would show the font's
glyph instead. Only 0x16E and 0x263 (a second 作; 作 is 0x1C3) are produced by
no UTF-16 input. The table also fixed three charmap readings (0x197 競,
0x242 聞, 0x26E 績), which were then confirmed from the 12-pixel glyphs.

## Other fonts in the file system

* `NitroFont.icg/.icl` – 8×8 4bpp tiles: ASCII plus Latin-1 accented letters.
* `0531font.icg` – 8×16-ish kana + upper-case Latin + digits (used for some menus).
* `Other_scene/tour_mode/v128_tour_font*.knce/.knch` – sprite font for tour mode.
