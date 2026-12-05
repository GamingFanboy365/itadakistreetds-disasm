# Message font

The dialogue/menu font is **not** a file: it is static ARM9 data.

* Pointer set up by `func_02042F78`: `[0x0219F90C] = 0x020C4180`.
* 743 glyphs (`0x020C4180`–`0x020C8A10`), text codes `0x0080`–`0x0366`.
* Each glyph: 25 bytes = 10×10 pixels, 2 bpp, row-major, MSB-first
  (4 pixels per byte). Colour 0 = background.
* Drawn by `func_02044EF0` (glyph blit into 8×16 4bpp tile columns) from
  `func_02044B14`, which advances the pen a **fixed 10 px** (9 px when its
  4th argument is set). A variable-width hack will be needed for English.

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
confirmed). Codes `0x189`–`0x18E` (術 星 月 皇 吊 審, tarot card names) are
blank in the ARM9 font and must be supplied at runtime from elsewhere — TODO.
`0x271`–`0x278` and `0x318`–`0x31A` are two-kana ligatures (e.g. `コネ クシ ョン`
for "Wi-Fiコネクション").

## Other fonts in the file system

* `NitroFont.icg/.icl` – 8×8 4bpp tiles: ASCII plus Latin-1 accented letters.
* `0531font.icg` – 8×16-ish kana + upper-case Latin + digits (used for some menus).
* `Other_scene/tour_mode/v128_tour_font*.knce/.knch` – sprite font for tour mode.
