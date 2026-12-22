# English translation patch

Everything for the English patch lives in this directory. It **must not bleed
into the main disassembly**:

* `asm/`, `config/`, `include/` and `itadaki.sha1` describe the original
  Japanese ROM. `make` must always rebuild it byte-identically. Never edit
  them for the translation.
* The patch is built **on top of** that ROM: translated files and code hacks
  from here are applied to a copy, and the output goes to `build/english/`.
* Shared tools in `tools/` (e.g. `msgtool.py`, `font.py`) may be used from here.
  Patch-only tools go in `english/tools/`.

## Building

```
make english
```

builds the Japanese ROM first (and checks it), then `english/tools/build.py`:

0. `english/tools/textcheck.py` measures every translated line (see
   *Translating* below) and stops the build if one is too wide for its window;
1. each `english/text/<path>.txt` (a `msgtool.py dump` script; `<path>` as
   under the ROM's `files/`, e.g. `english/text/msg/GameSysMsg.txt`) is built
   against the original `<path>.itms`, with the ASCII spellings in
   `font/charmap_en.txt` added to the character map;
2. every edited PNG under `english/graphics/` is imported into the file it was
   exported from (`tools/gfxedit.py`; the `.png.json` sidecar beside it names
   the files by their path in the ROM). Sheet PNGs (whole `.icg` or `.knch`
   tile sets) go first, then map PNGs (`.icg` + `.isc`), in path order. PNGs
   that touch the same tile set build on each other, so tiles one map adds
   are still there for the next;
3. `english/tools/font12.py` draws `font/latin12.txt` into a copy of the ARM9
   binary (`build/english/arm9.bin`), and `font10.py` draws `font/latin10.txt`
   into its 10×10 font and adds `hacks/vwf10.s`. `english/tools/hacks.py`
   links the resident hacks (`hacks/*.s` but `vwf10.s`, listed in `RESIDENT`) into
   `build/english/resident.bin` and writes the instructions they replace, in
   the ARM9 binary and in copies of the overlays they change
   (`build/english/overlay/`). Then `english/tools/strings.py` writes the
   inserted words of `english/text/strings/` into that ARM9 binary and the
   overlays. A word longer than the Japanese moves to a block after
   `resident.bin` (see *Inserted words* below);
4. `tools/ndsbuild.py` packs `build/english/itadaki_en.nds` with those files.
   A file that grew is moved after the last used byte of the ROM and the FAT
   and header 0x80 (used size) follow it. The patched ARM9 binary
   replaces the original. It is longer than the Japanese one, so the overlay
   table and overlay 0, which came right after it, move to the end too;
5. `english/tools/mkpatch.py` writes `build/english/itadaki_en.bps`, applies
   it again to check it, and writes `itadaki_en.ips` only when IPS can express
   the change. IPS offsets stop at 16 MiB and this ROM's data reaches
   0x2A16888, so any moved file means BPS only. Data that moved is copied
   from the original ROM by the patch rather than stored in it.

`mkpatch.py --apply <original> <patch.bps> <out>` applies a BPS patch.
A relocated file has been tested in an emulator: a lengthened `ThemeParkSysMsg`
moved past the old end of the ROM loads and shows its new text. So has a
graphics import: an edited map (one tile added to `saved_bg.icg`) and an
edited `.knch` sheet on the player-list screen both showed as drawn. On real
hardware, a player reports that the current patch runs without problems.

### Editing a graphic

```
python3 tools/gfxedit.py export-map build/extract/files/<dir>/<tiles>.icg \
    build/extract/files/<dir>/<pal>.icl build/extract/files/<dir>/<map>.isc \
    english/graphics/<dir>/<map>.png --width W
```

(or `export-sheet <tiles>.icg|.knch <pal>.icl english/graphics/<dir>/<name>.png`),
redraw the PNG keeping its palette indices, commit the PNG and its
`.png.json`, and run `make english`. Map width and the tile / palette / map
pairing are in `build/assets/manifest.txt`; which graphics need redrawing is in
[`graphics/catalogue.md`](graphics/catalogue.md). A tile set that grows must
still fit the VRAM the scene gives it; check the screen in an emulator.

### Menu labels drawn as sprites

The menus' labels (ツアーモード, フリープレイ, …) are sprite cells built from
16x16 pieces, one character each. `english/tools/labels.py` rebuilds them in
English the same way, one piece per letter, from the bold letters of
`graphics/labelfont.txt`, coloured like the originals (outline, gradient,
shading; each label keeps its cell's palette row). `graphics/labels.cfg`
lists the sprite files, the cells and their English (`~` marks the bobbing
copy a selected label switches to). `make english` runs it;
`python3 english/tools/labels.py --preview out.png` draws every label as the
game will. Done: the main menu and its submenus (the selected, unselected
and greyed-out labels and the panel titles in `Other_scene/park_main/`) and
the board's command menu, buttons, key hints, page arrows and help bubbles
(`sys/obj/v64_menu_1`, `trans_menu_2`, `trans_short_cut`, `trans_info_memu`,
`trans_help`). Words drawn into a cell's
own pixels (a balloon, an icon's name) are `=[x,y,w,h]` entries, in the
message font or the 10x10 font (`ink` lines).

Words drawn in background tiles (the board's stock, trade and auction
panels, the standings and status screens: エリア, 株価, 総資産 …) are redrawn by `english/tools/bglabels.py`
from `graphics/bglabels.cfg`, which lists each tile set, every map that uses
it and the boxes to redraw; the tile set never grows (it reuses the tiles
the old words held). `python3 english/tools/bglabels.py --preview out.png`
draws every redrawn map before and after.

### Text and the Latin font

Write English in `english/text/` as plain ASCII. `font/latin12.txt` redraws
the 12-pixel message font's existing Latin codes: A–Z, a–z, 0–9, the
half-width space (`0x14B`) and `! ? % + - / , . & < > " ' : ;`. It also sets
each glyph's width, so message windows draw English proportionally with no
code change. `font/charmap_en.txt` lets the text inserter take the ASCII space
and punctuation for those codes. Any other character still has to be in
`config/charmap.txt`.

Check a line's length before building:

```
python3 english/tools/font12.py build/extract/arm9.bin /tmp/arm9.bin \
    --preview /tmp/line.png --text 'Welcome to Fortune Street!'
```

This prints each line's width in pixels, counting the window's one-pixel gap
before every glyph, and draws the lines 4x enlarged. The line width differs
between windows. In the welcome window (`ThemeParkSysMsg` #173), a 206 px line
showed whole, and a 237 px line was cut off. Newlines are `{01}`.

Tested in an emulator: two English lines in that window, using every
punctuation mark above, drew as in the preview.

Text drawn into sprites (e.g. the square descriptions on the board) uses the
10×10 font instead. `font/latin10.txt` gives it the same characters, and
`hacks/vwf10.s` makes it advance by each Latin glyph's width instead of a fixed
10 px (`english/tools/font10.py` applies both; `--preview` measures a line).

[`PROCESS.md`](PROCESS.md) records what was done for the patch, why, and how
it was checked.

### Translating

1. Dump the Japanese file into place:
   `python3 tools/msgtool.py dump build/extract/files/msg/<name>.itms english/text/msg/<name>.txt`.
2. Replace each message's text, keeping the `#### <index>` headers. A message
   left out stays Japanese. Keep every control code except `{01}` (new line):
   `{48}` (wait for a button) and the codes that insert names and numbers must
   stay. `textcheck.py` reports a control code that went missing.
3. Use the words in [`text/terms.md`](text/terms.md).
4. Give the messages a width in [`text/limits.cfg`](text/limits.cfg) and run
   `python3 english/tools/textcheck.py`. Windows do not wrap: `TextBox_DrawText`
   drops whatever passes the window's right edge. Most board prompts size their
   window to the text. Text drawn with the 10×10 font (`fixed10` in
   `limits.cfg`, e.g. the square descriptions `GameSysMsg` #138–160) takes
   10 px a character. Where a window has fewer lines than a long text
   would need, end its `limits.cfg` line with `lines=<n>`; `textcheck.py`
   then counts the lines too (a window shows no more than it has). Where the
   window draws its page marker at the end of its last line, add
   `marker=<px>`: the most that line may hold.
5. `make english`, and check the screen in an emulator where you can.

Done: `GameSysMsg` (the board's system messages) and `ThemeParkSysMsg` (the
menus: opponent select and the character profiles, the board descriptions,
rule help, turn order, results and awards, member cards and friends,
records, collection, the music titles, the member registration) and
`ThemeParkCharaMsg` (the hub host's lines and the menu help), `CardMsg`
(the venture cards), `chanceEventMsg` (what each card does), `shopMsg`
(the Dress-Up Shop), `tutorial` (Jessica's five rule lessons) and
`WiFiMsg` (Nintendo WFC, the wireless lobby, trades and friend codes;
#126 and #127, two notes left by the developers, stay as they are) and
`casinoMsg` (the arcade games, with the Silver Tarot's parchment in
`strings/ov22.txt` and the Monster Colosseum's list in `strings/ov23.txt`)
and `TourMsg` (tour mode; 41 blank or placeholder messages the game never
shows stay as they are), the character names (`strings/arm9.txt`) and `avaterPartsName` (the
dress-up items, with their copies in `strings/arm9.txt` and
`strings/ov01.txt`), `MultiPlayMsg` (the link lobby) and `DLChildMsg`
(DS Download Play), and the character talk in `msg/chara` (the
balloon lines of all 22 characters, `AITalk*`, and the three helpers,
`OjamaTalk*`). Message
#76 of `ThemeParkSysMsg`, a row of あ, is a test string and stays as it is.

### Inserted words

Some words are not in message files but are UTF-16 strings in the code
modules, found through pointers. Examples are the square names on the board
panels, the vacant-plot buildings and the shop grades (`{2D}`, `{24}`).
`english/text/strings/<module>.txt` (`arm9.txt`, `ov11.txt`, …) translates
them, one per line: the RAM address of the Japanese string, a space, the
English (then, optionally, two or more spaces, `#` and a note such as the
Japanese). `python3 english/tools/strings.py dump <module>` lists a module's
strings with their addresses (add `--all` for those with no pointer);
`python3 english/tools/boardnames.py` lists each board's name, districts and
shops.

* ASCII punctuation is written as the full-width characters the game's
  UTF-16-to-glyph table knows (`Font_Utf16ToGlyph`); any other ASCII would
  draw as '－'. `%ld`, `%d` and `%s` stay ASCII, because some lines go
  through `swprintf`.
* A translation that fits over the Japanese string is written in place.
  A longer one moves to a block that a third autoload entry copies to
  `0x02256FE0` when the game boots. That is the start of the main arena,
  just after the largest overlay, and the arena now starts after the block.
  Every pointer word to the old string is changed. An ARM9 string can be
  named from any module; an overlay string is looked up in its own overlay
  only, because the board overlays share one load address.
* A string that is a field of a structure is written `@<address> <text>`:
  the board's name (26 bytes) and the district names (16 bytes: seven
  characters) in the board data. A longer English name goes to the block, and
  the field gets the character U+E000 and the name's address
  (`hacks/strptr.s` makes every text routine follow it). A district name can
  also have a short form, `@<address> <full>|<short>`, for the tables with
  the least room (the stock list and exchange, the player's status list, the
  venture cards' area panel).
* A single pointer word can be given new text with `*<address> <text>`
  (the word's address): the text goes to the block and only that word
  changes. Overlay 1's board-name tables use it, because other words that
  are not string pointers hold the same address as their first names.
* Give each range a width in `text/limits.cfg` (addresses in hex) and run
  `textcheck.py`. The board overlays' names are checked by kind (board,
  district, short district, shop) against the room each screen has.

Done: square names, buildings, shop grades and the building descriptions
(panel and build menu), in `strings/arm9.txt`; the board, district and shop
names of all 15 boards, in `strings/ov04.txt`–`ov18.txt` (see `PROCESS.md`
for the sources and the room on each screen); the board names in overlay
1's menus (map select, rule settings, records, tour mode, wireless lobby),
in `strings/ov01.txt`. Not done yet:
* the Monster Colosseum monsters (`{41}`, `0x020B8180`), spells (`{43}`,
  `0x020B81B0`) and avatar parts (`{45}`, `0x020B81BC`), to be translated
  with the casino, shop and Wi-Fi messages that use them;
* the headings around these names drawn in other background sets than the
  board's (`graphics/catalogue.md`).

### Names

The series is called **Fortune Street** in the English text: いただきストリート
becomes Fortune Street. That is the name the Wii game of the series was
released under in North America. Check every other official English name
before using it.

## Layout

| Path | Contents |
|---|---|
| `english/text/` | translated message scripts, one `.txt` per `.itms` (same format as `msgtool.py dump`); `strings/` (inserted words, by module and address); `terms.md` (English terms), `limits.cfg` (window widths) |
| `english/font/` | Latin glyphs as text pixel art: `latin12.txt` (12-pixel message font), `latin10.txt` (10×10 sprite font); `charmap_en.txt` (ASCII spellings for the text inserter) |
| `english/graphics/` | [`catalogue.md`](graphics/catalogue.md): every graphic with Japanese text drawn in; re-drawn graphics (source PNGs, made with `tools/gfxedit.py export-map` / `export-sheet` and imported back with `import-map` / `import-sheet`) |
| `english/hacks/` | code changes as assembly sources, never edits to `asm/`: `vwf10.s` (variable widths for the 10×10 sprite font), `vwf10_measure.s` (centres that font's strings by those widths), `strptr.s` (long names in short fields, short district names), `panels.s` (the shop panels' district header), `mapselect.s` (two-line names on the map select screen), `casino.s` (a gap between letters in the arcade window, the Monster Colosseum list's columns), `names.s` (names wider than their label keep their first letter; the 2 × 2 name cells cut an English name by width); `patch.inc` (macros) |
| `english/tools/` | patch-only build scripts |
| `build/english/` | build output: patched ROM, `.bps` (and `.ips` when possible) (git-ignored) |

## Things to remember (from the disassembly so far)

* Text: `msg/*.itms` and `msg/chara/*.itms`; see `docs/formats/itms.md`.
* `files.narc` (Huffman-compressed NARC) holds second copies of
  `CardMsg`, `chanceEventMsg`, `DLChildMsg` and `GameSysMsg`. No code opens it
  (`docs/unused_content.md`), so only the files under `msg/` need translating.
* Message windows already draw proportionally from the 12-pixel font
  `gFontGlyphs12` with per-glyph widths in `gFontGlyphWidths`
  (`docs/formats/font.md`). The original Latin letters there are all 8 px
  wide; `font/latin12.txt` replaces their pixels and widths.
* Text drawn into sprites uses `TextCanvas_PutGlyph` and the 10×10 font,
  which advance a fixed 10 px; `hacks/vwf10.s` gives its Latin glyphs their
  own widths. `TextSprite_SetString` centres or right-aligns such text from
  its length; `hacks/vwf10_measure.s` makes it use the same widths.
* Font codes 0x189–0x18E are blank in the 10×10 font but present in the
  12-pixel one.
* Lower-case a–z already exist in both fonts (0x16F–0x188).
