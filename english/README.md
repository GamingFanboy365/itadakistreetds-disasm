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
   against the original `<path>.itms`;
2. `tools/ndsbuild.py` packs `build/english/itadaki_en.nds` with those files.
   A file that grew is moved after the last used byte of the ROM and the FAT
   and header 0x80 (used size) follow it;
3. `english/tools/mkpatch.py` writes `build/english/itadaki_en.bps`, applies
   it again to check it, and writes `itadaki_en.ips` only when IPS can express
   the change. IPS offsets stop at 16 MiB and this ROM's data reaches
   0x2A16888, so any moved file means BPS only.

`mkpatch.py --apply <original> <patch.bps> <out>` applies a BPS patch.
The text inserter only accepts characters the font has: there is no ASCII
space or punctuation yet (use U+3000 until the Latin font milestone).
A relocated file has been tested in an emulator: a lengthened `ThemeParkSysMsg`
moved past the old end of the ROM loads and shows its new text. Not yet tested
on hardware.

## Layout

| Path | Contents |
|---|---|
| `english/text/` | translated message scripts, one `.txt` per `.itms` (same format as `msgtool.py dump`) |
| `english/font/` | new Latin font (10×10 2bpp, or a replacement), source images + converter |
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
  (`docs/formats/font.md`). Latin letters there are all 8 px wide, so
  proportional English needs new glyph pixels and width bytes, not a new
  renderer.
* Text drawn into sprites uses the fixed 10 px renderer (`TextCanvas_PutGlyph`)
  and the 10×10 font; that path would still need a variable-width change if
  it shows English text.
* Font codes 0x189–0x18E are blank in the 10×10 font but present in the
  12-pixel one.
* Lower-case a–z already exist in both fonts (0x16F–0x188).
