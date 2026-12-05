# `.isc` — background map

290 files. Raw NDS text-BG screen entries, no header, `u16` each:

| bits | meaning |
|---|---|
| 0–9 | tile number in the BG's tile set ([`.icg`](icg.md)) |
| 10 | horizontal flip |
| 11 | vertical flip |
| 12–15 | 16-colour palette row (4bpp) |

Every `.isc` the code names directly is loaded to the heap
(`func_020325BC`, or `func_02032634` for 5 of them, which uses an aligned
allocation) and copied into BG map VRAM later. So the file has no
width or height. Two kinds exist:

* **Screens**: 512, 768, 1024, 2048 or 4096 entries. Those that are
  32 tiles wide (32×16, 32×24, 32×32) are row-major. A 64-wide map is stored
  as 32×32 blocks, and whether 2048 entries means 64×32 or 32×64 depends on
  the BG's size setting (BGxCNT), which the extractor does not trace yet.
* **Fragments**: any other size (e.g. 448 bytes), copied into part of a
  map by code that knows the width. Their width is not in the file. The
  extractor guesses it from the tile numbers: in a tile sheet 32 tiles wide,
  the tile below is usually +0x20. Such guesses are marked as unproven.
