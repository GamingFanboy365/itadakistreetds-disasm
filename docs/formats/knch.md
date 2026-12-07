# `.knch` — sprite tiles ("KnCH")

202 files. Raw OBJ tile data for the [`.knce`](knce.md) with the same name.

```
0x00  char[4]  "KnCH"
0x04  u32      size
0x08  u16      header size, counted from 0x04 (always 8)
0x0A  u16      byte count
0x0C  data     4bpp (32 bytes/tile) or 8bpp (64 bytes/tile), as the cells say
```

`Knch_LoadToObjVram(path, engine, vram_offset, ctx)` loads the file to the heap
(`Knch_LoadFile`, i.e. `File_LoadToHeap`). `Knch_CopyToObjVram` copies `byte count`
bytes from `0x04 + header size`. It copies to main OBJ VRAM
(`GX_LoadOBJ`) when `engine` is 1, otherwise to sub OBJ VRAM
(`GXS_LoadOBJ`), at `vram_offset`. It also stores `vram_offset` in
`ctx+0x2c`, so the OAM builder can turn it into a tile number. The return
value is the byte count, which callers add to the next free offset
(`ObjVram_GetNextOffset` / `ObjVram_SetNextOffset`).

The file holds no palette. Which palette a sprite uses is decided by the
scene code (see [graphics.md](graphics.md)).
