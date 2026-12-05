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

## Layout (planned)

| Path | Contents |
|---|---|
| `english/text/` | translated message scripts, one `.txt` per `.itms` (same format as `msgtool.py dump`) |
| `english/font/` | new Latin font (10×10 2bpp, or a replacement), source images + converter |
| `english/graphics/` | re-drawn graphics that have Japanese text baked in (source PNGs) |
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
