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
   binary (`build/english/arm9.bin`);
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
punctuation mark above, drew as in the preview. The 10×10 fixed-width font
used for text drawn into sprites is unchanged; its Latin letters are still the
original 8-pixel ones.

### Names

The series is called **Fortune Street** in the English text: いただきストリート
becomes Fortune Street. That is the name the Wii game of the series was
released under in North America. Check every other official English name
before using it.

## Layout

| Path | Contents |
|---|---|
| `english/text/` | translated message scripts, one `.txt` per `.itms` (same format as `msgtool.py dump`) |
| `english/font/` | `latin12.txt` (Latin glyphs for the 12-pixel message font, as text pixel art) and `charmap_en.txt` (ASCII spellings for the text inserter) |
| `english/graphics/` | [`catalogue.md`](graphics/catalogue.md): every graphic with Japanese text drawn in; re-drawn graphics (source PNGs, made with `tools/gfxedit.py export-map` / `export-sheet` and imported back with `import-map` / `import-sheet`) |
| `english/hacks/` | ARM9/overlay code changes (variable-width font, etc.) as separate patch sources, never edits to `asm/` |
| `english/tools/` | patch-only build scripts |
| `build/english/` | build output: patched ROM + `.ips` (git-ignored) |

## Things to remember (from the disassembly so far)

* Text: `msg/*.itms` and `msg/chara/*.itms`; see `docs/formats/itms.md`.
* `files.narc` (Huffman-compressed NARC) holds second copies of
  `CardMsg`, `chanceEventMsg`, `DLChildMsg` and `GameSysMsg`. Check which copy
  the game reads, and patch both if needed.
* Message windows already draw proportionally from the 12-pixel font
  `gFontGlyphs12` with per-glyph widths in `gFontGlyphWidths`
  (`docs/formats/font.md`). The original Latin letters there are all 8 px
  wide; `font/latin12.txt` replaces their pixels and widths.
* Text drawn into sprites uses the fixed 10 px renderer (`TextCanvas_PutGlyph`)
  and the 10×10 font; that path would still need a variable-width change if
  it shows English text.
* Font codes 0x189–0x18E are blank in the 10×10 font but present in the
  12-pixel one.
* Lower-case a–z already exist in both fonts (0x16F–0x188).
