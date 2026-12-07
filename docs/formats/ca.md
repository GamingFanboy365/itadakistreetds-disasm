# `.ca`: compressed pack containers (`dl/`)

All 223 `.ca` files are in `dl/`. Each is one [pack container](arc.md)
compressed with the DS BIOS Huffman format:

| offset | size | field |
|---|---|---|
| 0 | 1 | 0x28: Huffman, 8-bit symbols |
| 1 | 3 | decompressed size |
| 4 | 1 | `t`: the tree takes (`t` + 1) × 2 bytes, this byte included (it varies per file) |
| 5 | … | tree, then the bit stream in 32-bit words |

All 223 start with 0x28 and decompress (with `tools/ndscomp.py`) to exactly
the stated size. Every decompressed file has the
[`.arc` layout](arc.md): `n`, `n` offsets with the last one equal to the
size, `n − 1` entries, mostly Nitro 3D files.

Their names follow the main files (`ab00_00n.ca` beside
`AvaMotion/ab00_00n.arc`, `cd_10.ca` beside `chara/cd_10.arc`), but the
contents differ (for example `ab00_00n.ca` decompresses to 69,408 bytes;
`ab00_00n.arc` is 104,272).

## Who reads them

The main game's code names no `.ca` file. `dl/main.srl` is a separate DS
program (its header title is `dice ds`) that the game offers over DS
Download Play: the table at arm9 0x020AF36C is laid out as the SDK's
`MBGameRegistry` (ROM path `/dl/main.srl`, two UTF-16 strings, icon
`/mb/dl_banner.icg` / `.icl`, ggid 0x352, 4 players), and
`MbParent_RegisterFile` reads the program with `MB_ReadSegment` and passes it to
`MB_RegisterFile`. That program's data contains the name `cm_09.ca`. It is
not disassembled here, so which entry of a `.ca` it uses for what is not
known.
