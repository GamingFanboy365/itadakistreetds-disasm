# Board map data (overlays 4–19)

The boards are not files. Each one is a data-only overlay, and all of them
load at 0x0224E7A0. Map `m` (0–14) is overlay-table entry `m` + 0xC
(`Overlay_LoadEntry`, table 0x020BB780: entries 0xC–0x1A are overlays 4–18).
The pointer to its header is `0x020BD770[m]`. `BoardMap_Load`, `MapPreview_Build`
and `MapSelect_PrintMapValue` take the header from that table.

Map 14 is the tutorial board: `ScenePark_Update` loads it directly with
mode 4 at board data +0x10A, and the board then runs
`/script/tutorial/ruleNN.bin` (see [wiki/boards/14_tutorial.md](../../wiki/boards/14_tutorial.md)).

Overlay 19 (entry 0x1B) holds a sixteenth map, with header id 0x7F, an empty
name and districts named `Area01`–`Area06` with no squares listed. Its only
reader found is `MapPreview_BuildOverlay1B`, which builds a preview from the
header at 0x0224E7A4.

`make assets` runs `tools/boards.py`, which writes `build/assets/boards/`:
one `board_NN.txt` per map with every field below, and `board_NN.svg`, a
schematic of the squares at their grid positions with a line per link.

## Header

| offset | size | field | read by |
|---|---|---|---|
| 0x00 | 4 | map id (0–14; 0x7F in overlay 19) | `BoardMap_Load` → map +0, `BoardMapObj_Create` |
| 0x04 | 0x1A | name, UTF-16 | copied to map +4; `MsgCC36_InsertMapName` |
| 0x1E | 1 | district count | `BoardMap_Load` |
| 0x1F | 1 | square count `n` | `BoardMap_Load`, `MapPreview_Build` |
| 0x20, 0x21 | 1, 1 | extent in grid steps; × 24 → map +0x1E, +0x20 | `Smap_SetupSquares` (origin) |
| 0x24 | 4 | → district records | `District_InitFromMapData` |
| 0x28 | 4 | → square records | `Square_InitFromMapData`, `MapPreview_Build` |
| 0x2C | 4 | → link table (map +0x6C and +0x70) | `Square_ResetAtCell`, `Square_GetNeighbor`, `BoardMapObj_GetExitMask` |
| 0x30 | 4 | → shop-name pointers (map +0x74 = board data +0x1CC) | `MsgCC10_InsertSquareName` |
| 0x34 | 4 | default target amount → map +0x5C (= board data +0x1B4) | `ScenePark_Update` copies board +0x1B4 to the target amount at board +0x128 after `BoardMap_Load`; `MapSelect_PrintMapValue` prints it as `%dG`. Rule settings, tour mode (table 0x0223906A) and `WlBoardStart_SetRules` / `Download_SetRules` set +0x128 their own way |
| 0x38 | 4 | dice maximum → map +0x60 | board data +0x1B8 → dice +0x24 |
| 0x3C | 4 | starting cash → map +0x64 | board data +0x1BC → `Player_Init` (`Board_InitPlayers`) |
| 0x40 | 4 | prize money base → map +0x54 | board data +0x1AC, `Player_CalcPrizeMoney` |
| 0x44 | 4 | prize money step → map +0x58 | board data +0x1B0, × (level − 1) |

## District record (0x20 bytes)

`District_InitFromMapData` copies all 0x20 bytes.

| offset | size | field |
|---|---|---|
| 0x00 | 0x10 | name, UTF-16 (`MsgCC0F_InsertDistrictName`) |
| 0x10 | 6 × s16 | square indices (`District_GetSquare`); only the first `count` are used, later slots can hold stale values |
| 0x1C | 1 | `count` (the square count in `District_CalcStockPrice`) |
| 0x1D | 1 | copied to each of its squares' +0x1E by `District_Reset` |
| 0x1E | 2 | not read by the code traced so far |

## Square record (10 bytes)

`Square_InitFromMapData` copies these fields into the 0x28-byte square:

| offset | size | field | square field |
|---|---|---|---|
| 0 | 1 | shop name index (shops; see below) | +0 |
| 1 | 1 | type (0xA becomes 5 when board data +0x10A is 5) | +1 |
| 2 | 1 | district | +3 (`Square_GetDistrict`) |
| 3 | 1 | not copied | |
| 4 | 2 | base value | +4 |
| 6 | 2 | base of the payment | +6 |
| 8 | 2 | not copied | |

A type 0xB square's name is `names[byte 0]`, with `names` the pointer array at
header +0x30 (`MsgCC10_InsertSquareName`). The type labels in the dump are
the game's own strings from the table `SquareType_GetLabel` reads
(0x020B68F0, entries 0–0x17). That function shows type 0xF with entry 0x15
on maps 0–6 and 14, and type 0x11 on map 8 with entry 0x16 or 0x17 depending
on board data +0x1C0.

## Link table (12 bytes per square)

| offset | size | field | read by |
|---|---|---|---|
| 0, 1 | s8, s8 | grid x, y: world position (x + 1) × 24, (y + 1) × 24 | `Square_ResetAtCell`; × 4 px in `MapPreview_Build` |
| 2 | 1 | copied to square +8 | `Square_InitFromMapData` |
| 3 | 1 | not copied | |
| 4 | 4 × u8 | neighbour square per slot 0–3, 0xFF = none | `Square_GetNeighbor` |
| 8 | 4 × u8 | exit masks | `BoardMapObj_GetExitMask` |

The slots are not compass directions. In map 0 they run diagonally.

`BoardMapObj_GetExitMask(obj, square, …, set, from)` reads the masks. When
`from` is the neighbour in slot `j`, mask byte `j` lists the slots
(bit `i` = slot `i`) the piece may leave by. When `from` is 0xFF, or that
byte is 0, the four bytes are OR'd together. A slot is then kept only if the map
object's own neighbour for it is not 0xFF, is not `from`, and passes the
object's vtable +0x40 check. On a two-way square the masks are `2 1 0 0`, so
a piece cannot turn back.

The `set` argument selects entries `set × n` onward of the table. It is kept
on maps 2, 6, 8 and 11; every other map uses set 0. On map 2 the mask entry
of a type 0x14 square is read from square 0's entry (its neighbours still
come from the map object's table). Maps 6, 8 and 11 hold a second set of `n`
entries, and in both sets every link is mutual.

On map 2 the type 0x14 squares have no links of their own. Neighbouring
squares link to them one way.
