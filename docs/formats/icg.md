# `.icg` — background tiles

77 files. Raw 8×8 tile data, no header. 4bpp tiles are 32 bytes
(two pixels per byte, low nibble first) and 8bpp tiles are 64 bytes.
The file does not say which depth it uses; the BG's control register does
(BGxCNT bit 7, see [graphics.md](graphics.md)).

Usually loaded whole with `func_020326B4(path, dest)`. `dest` is a BG
character base from the SDK getters (`G2_GetBGnCharPtr` = main engine,
`G2S_GetBGnCharPtr` = sub engine), so the code shows which engine and BG a
tile set goes to. A few are loaded to the heap (`func_020325BC`) instead.

The palette and maps that go with a tile set are separate files
([`.icl`](icl.md), [`.isc`](isc.md)), paired only by the scene code.

Fonts: `0531font.icg`, `0531font_0a.icg` and `NitroFont.icg` are covered in
[font.md](font.md).
