# `.isc` — background map

290 files. Raw NDS text-BG screen entries, no header, `u16` each:

| bits | meaning |
|---|---|
| 0–9 | tile number in the BG's tile set ([`.icg`](icg.md)) |
| 10 | horizontal flip |
| 11 | vertical flip |
| 12–15 | 16-colour palette row (4bpp); on an 8bpp BG with extended palettes on, the 256-colour palette within the BG's extended slot (otherwise unused) |

Every `.isc` the code names directly is loaded to the heap
(`File_LoadToHeap`, or `File_LoadToHeapAligned` for 5 of them, which uses an aligned
allocation) and copied into BG map VRAM later. So the file has no
width or height. Two kinds exist:

* **Screens**: 512, 768, 1024, 2048 or 4096 entries. Those that are
  32 tiles wide (32×16, 32×24, 32×32) are row-major. A 64-wide map is stored
  as 32×32 blocks, and whether 2048 entries means 64×32 or 32×64 depends on
  the BG's size setting (BGxCNT), which the extractor reads from the code
  where it can (see [graphics.md](graphics.md)).
* **Fragments**: any other size (e.g. 448 bytes), copied into part of a
  map by code that knows the width. Their width is not in the file. The
  extractor takes it from the code when a rectangle copier is passed the
  heap copy with a constant width (see [graphics.md](graphics.md)).
  Otherwise it guesses from the tile numbers: in a tile sheet 32 tiles
  wide, the tile below is usually +0x20. Such guesses are marked as
  unproven.

Tile numbers count from the BG's char base, not from the start of the
`.icg`. When the code loads a tile set at an offset (main BG1 +0x6000 on
the board), the map's first tile of that set is offset / tile size.

Tile numbers count 32-byte tiles on a 16-colour BG and 64-byte tiles on a
256-colour BG (BGxCNT bit 7). The ending pictures (`end_u_*.isc`, main BG1
`0x784`) and the title castle (`title_bg_main01_*.isc`, main BG0 `0x2088`)
are 256-colour.
