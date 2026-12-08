# How the English patch is made

A running record of the work on the English patch: what was done, why, how
it was checked, and what is still open. Newest entries are at the bottom.
Everything here can be checked against the files in this repository; the
disassembly (`asm/`, `docs/`) is the evidence for every statement about how
the game works.

How the work is done, in general:

* The Japanese ROM is never changed by the patch sources. `make` must still
  rebuild it byte for byte; `make english` builds the English ROM from a copy.
* Every change to the game's code is a source file in `english/hacks/` with
  the original instructions it replaces written next to it, and the tool that
  applies it checks those original bytes first.
* Official English names and terms come from the Fortune Street localization
  (the North American release of the series' Wii game) wherever that game has
  the same thing. They are listed in [`text/terms.md`](text/terms.md).
* Changes are tested in an emulator where a screen can be reached. Where one
  was not reached, the entry says so. Nothing has been tested on hardware yet.
* The translation is done by Claude (an AI model by Anthropic), working from
  the Japanese text in the ROM. Corrections are welcome.

## Pipeline

* Patch built on top of the Japanese ROM: translated message files are
  rebuilt with `tools/msgtool.py` (it re-points every message, so a
  translation may be longer than the Japanese), then the ROM is repacked and
  a BPS patch is made (`english/tools/build.py`, `mkpatch.py`).
* A message file that grows is moved past the end of the ROM. Tested in an
  emulator: a lengthened `ThemeParkSysMsg` loaded and showed its new text.
* Graphics with Japanese drawn in are catalogued in
  [`graphics/catalogue.md`](graphics/catalogue.md). Edited PNGs are imported by
  `make english`. Tested in an emulator with an edited map and an edited
  sprite sheet (test edits only, no English graphics yet).

## Latin font for message windows

* Found in the code: message windows already draw the 12-pixel font
  proportionally, each glyph as wide as its byte in `gFontGlyphWidths`
  (`docs/formats/font.md`). The font's Latin letters were all 8 px wide.
* Drawn for this project: A–Z, a–z, 0–9, a half-width space and 16 punctuation
  marks in [`font/latin12.txt`](font/latin12.txt), in the game's letter/shadow
  colours, with proportional widths. They replace the existing Latin glyphs
  (same character codes), so no code change was needed.
* `font/charmap_en.txt` lets the text be written in ASCII.
* Checked: a window adds one blank column before each glyph, so each glyph is
  its letter plus one shadow column. Tested in an emulator in the
  `ThemeParkSysMsg` #173 window: two English lines with every punctuation mark
  drew as previewed.

## Window widths

* Found in the code: `TextBox_DrawText` does not wrap. When a line reaches the
  window's edge, the rest of the line is skipped. Seen in the emulator: a
  237 px line lost its last word in a window that showed 206 px.
* So `english/tools/textcheck.py` measures every translated line with the
  English fonts against a width per message in
  [`text/limits.cfg`](text/limits.cfg), and checks that no control code was
  lost. `make english` runs it first and stops on a problem. Names and numbers
  inserted at run time count as a fixed, generous width.

## GameSysMsg (board system messages)

* All 166 messages translated, using the Fortune Street terms.
* Seen in an emulator: #56 in the stock screen's fixed box, #116 in the help
  box of the options screen, #138 in the bank's square-description panel.
  The buy/invest/auction prompts were not reached in the emulator and are
  checked by width only. Their windows are sized to the text (seen with the
  Japanese prompts), so lines may use most of the screen.
* Corrections: #116 "Canceling and returning to the game." became "Cancel and
  return to the game." — it describes what the Cancel button does. #95 the same.
* Not yet translated: words the game inserts that are not in message files.
  The vacant-plot buildings, shop grades, Monster Colosseum monsters, spells
  and avatar parts are UTF-16 strings in ARM9 (listed in `english/README.md`).
  District, shop and board names are in the board data. The square names
  above the descriptions (e.g. ぎんこう) are still Japanese.

## Variable widths for the 10×10 sprite font

* Found in the emulator: the board's square descriptions (`GameSysMsg`
  #138–160) are not drawn in a message window but into a sprite, with the
  10×10 font. Found in the code: `TextCanvas_PutGlyph` advances the pen a
  fixed 10 px (9 px in one mode) after every glyph, so English there was
  limited to 9 letters a line, each in a 10 px cell.
* Drawn for this project: [`font/latin10.txt`](font/latin10.txt), the same 78
  characters for the 10×10 font, smaller (6 px capitals, descenders below),
  with the shadow and outline colours the font's own glyphs use.
* Code change [`hacks/vwf10.s`](hacks/vwf10.s): one instruction of
  `TextCanvas_PutGlyph` becomes a branch to a ten-instruction routine that
  looks up the advance of the Latin glyphs in a 105-byte table; every other
  glyph still advances 10 px. Routine and table are written over the font's
  glyph slots for codes 0x189–0x18E, which are blank in this font, so the
  ARM9 binary keeps its size. `english/tools/font10.py` checks that those
  bytes are blank and that the replaced instruction is the expected one.
* Checked in the code: `TextCanvas_BlitGlyph` only paints canvas pixels that
  are still blank, so letters placed closer than 10 px keep each other's
  pixels; neighbouring letters share an outline column.
* Tested in an emulator: the bank's description panel shows the English text
  with the new widths and fits the panel (84 px for text, measured there).
* Known limits: those six codes (術 星 月 皇 吊 審) can no longer be drawn with
  the 10×10 font (they were blank in it already).
* Later (see *Inserted words*): centring by 10 px a character did cause a
  problem, and is now fixed.

## Inserted words: square names, buildings, shop grades

* Found in the code: the names on the board's square panels, the vacant-plot
  buildings (`{2D}` in messages), the shop grades (`{24}`) and the building
  descriptions are not in message files. They are UTF-16 strings in the ARM9
  binary, reached through pointer tables (`SquareType_GetLabel` at
  `0x020346A0`, tables at `0x020B68F0`, `0x020B69B0`, `0x020B69D0`,
  `0x020BAD58` and `0x020BB178`).
* New tool `english/tools/strings.py` and files `english/text/strings/`: one
  line per string, the RAM address of the Japanese and the English. A
  translation that fits is written over the Japanese.
* Most English names are longer than the Japanese, and the ARM9 binary has no
  free space for them. Checked in the code: `do_autoload` (`0x020009FC`)
  copies every entry of the module's autoload list, however many there are,
  and the main arena starts at `0x02256FE0`, just after the largest overlay
  (`data_020089F0`, returned by `OS_GetInitArenaLo`). So the tool adds a
  third autoload entry: a block appended to the ARM9 binary, copied to
  `0x02256FE0` at boot. The arena start moves past it and every pointer to a
  moved string is changed. 108 strings moved (about 3 KB).
* The longer ARM9 binary covers the overlay table and overlay 0, which came
  right after it in the ROM. `tools/ndsbuild.py` now moves both to the end of
  the ROM. With unchanged input it still rebuilds the Japanese ROM byte for
  byte (checked). `english/tools/mkpatch.py` now copies moved data from the
  original ROM, so the patch stays small (31 KB).
* Found in the code: the game's UTF-16-to-glyph table maps ASCII letters,
  digits, space, + and - to their glyphs and every other ASCII character to
  '－'. The tool writes punctuation as the full-width characters it does map.
  The second line of a building panel goes through `swprintf` (a
  16-character buffer), so `%ld` stays ASCII and `%` elsewhere becomes the
  full-width ％.
* Names follow Fortune Street where that game has the same square: Bank,
  Shop, Vacant Plot, Spade, Heart, Diamond, Club, Change-of-suit, Venture,
  Take-a-break, Boon (ラッキー), Boom (超ラッキー), Arcade, Stockbroker,
  Roll-on, Backstreet (旅の扉), Switch, Cannon, Magmalice; buildings
  Checkpoint, Circus, Balloonport, Estate Agency. Fortune Street has no
  shrine or bar (it has a Tax Office and a Home instead), so しんでん and さかば
  are Shrine and Bar. Translated as written: 土管 Warp Pipe, 火山噴火スイッチ
  Eruption Switch, 木の店 Wood Shop. The shop grades are Paper, Straw, Wood,
  Copper, Silver and Gold Shop, then Grand Cross.
* Found in the emulator: a shop's panel shows its grade centred above the
  picture, and "Straw Shop" lost its first letter. `TextSprite_SetString`
  centres a string by counting 10 px a character, but the English letters
  are narrower. The fix is code change
  [`hacks/vwf10_measure.s`](hacks/vwf10_measure.s): three instructions of
  `TextSprite_SetString` call a routine that adds up the same widths
  `vwf10.s` uses. Text with no Latin letters measures exactly as before. The
  routine sits at the start of the boot-loaded block, because the `vwf10.s`
  area is full.
* Tested in an emulator: the Bank, Arcade and Club panels show their English
  names; "Paper Shop" and "Straw Shop" are centred and whole. Not reached in
  the emulator: the vacant-plot build menu and the building panels (their
  lines are checked by `textcheck.py`: 84 px on the panel, 120 px in the
  menu, which is the width of the Japanese's longest line there).
* Not done yet: board, district and shop names (board overlays; district
  names are fixed 16-byte fields, so longer English needs a code change), and
  the casino monsters, spells and avatar parts.
