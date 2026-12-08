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
   into its 10×10 font and adds `hacks/vwf10.s`;
4. `tools/ndsbuild.py` packs `build/english/itadaki_en.nds` with those files.
   A file that grew is moved after the last used byte of the ROM and the FAT
   and header 0x80 (used size) follow it. The patched ARM9 binary
   replaces the original;
5. `english/tools/mkpatch.py` writes `build/english/itadaki_en.bps`, applies
   it again to check it, and writes `itadaki_en.ips` only when IPS can express
   the change. IPS offsets stop at 16 MiB and this ROM's data reaches
   0x2A16888, so any moved file means BPS only.

`mkpatch.py --apply <original> <patch.bps> <out>` applies a BPS patch.
A relocated file has been tested in an emulator: a lengthened `ThemeParkSysMsg`
moved past the old end of the ROM loads and shows its new text. So has a
graphics import: an edited map (one tile added to `saved_bg.icg`) and an
edited `.knch` sheet on the player-list screen both showed as drawn. Not yet
tested on hardware.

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
   10 px a character.
5. `make english`, and check the screen in an emulator where you can.

Some inserted words do not come from message files: the vacant-plot
buildings and shop grades (`{2D}`, `{24}`; UTF-16 tables at `0x020B69B0` and
`0x020B69D0`), the Monster Colosseum monsters (`0x020B8180`), spells
(`0x020B81B0`) and avatar parts (`0x020B81BC`) are UTF-16 strings in ARM9.
District, shop and board names come from the board data. None of these are
translated yet.

### Names

The series is called **Fortune Street** in the English text: いただきストリート
becomes Fortune Street. That is the name the Wii game of the series was
released under in North America. Check every other official English name
before using it.

## Layout

| Path | Contents |
|---|---|
| `english/text/` | translated message scripts, one `.txt` per `.itms` (same format as `msgtool.py dump`); `terms.md` (English terms), `limits.cfg` (window widths) |
| `english/font/` | Latin glyphs as text pixel art: `latin12.txt` (12-pixel message font), `latin10.txt` (10×10 sprite font); `charmap_en.txt` (ASCII spellings for the text inserter) |
| `english/graphics/` | [`catalogue.md`](graphics/catalogue.md): every graphic with Japanese text drawn in; re-drawn graphics (source PNGs, made with `tools/gfxedit.py export-map` / `export-sheet` and imported back with `import-map` / `import-sheet`) |
| `english/hacks/` | code changes as assembly sources, never edits to `asm/`: `vwf10.s` (variable widths for the 10×10 sprite font) |
| `english/tools/` | patch-only build scripts |
| `build/english/` | build output: patched ROM + `.ips` (git-ignored) |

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
  own widths.
* Font codes 0x189–0x18E are blank in the 10×10 font but present in the
  12-pixel one.
* Lower-case a–z already exist in both fonts (0x16F–0x188).
