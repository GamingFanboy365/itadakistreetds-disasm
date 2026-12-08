# Graphics: how the pieces fit, and the extractor

The 2D graphics are split over several headerless files:

| file | holds | page |
|---|---|---|
| `.icg` | BG tiles | [icg.md](icg.md) |
| `.isc` | BG map (screen or fragment) | [isc.md](isc.md) |
| `.icl` | palette (BGR555) | [icl.md](icl.md) |
| `.knce` | sprite cells (metasprites) and animations | [knce.md](knce.md) |
| `.knch` | sprite tiles | [knch.md](knch.md) |

No file says which tiles, map and palette belong together. Each is loaded by
its own call in the scene code. The pairing, the palette slot and even the
colour depth live only in the code. The fonts are on [font.md](font.md).
The 3D models (`.nsbmd` etc.) are standard Nitro formats. They are stored in
the `chara/*.arc`, `AvaMotion/*.arc` and `dl/*.ca` containers and in several
pack `.bin` files, described on [arc.md](arc.md).

## Extractor: `make assets`

Bring your own ROM: `make extract` first. `make assets` then runs
`tools/assets.py build/extract build/assets`. Everything is written under
`build/assets/`, which git ignores; nothing extracted is committed.

```
build/assets/verified/     colours, and the layout they are drawn in, proven from the code
build/assets/unverified/   anything else (see the manifest for why)
build/assets/arc/          container entries, split (see arc.md)
build/assets/font/         the 10x10 fixed font and the 12px variable-width font
build/assets/manifest.txt  one line per file: tier, and where each piece came from
```

`verified/tex/` and `unverified/tex/` hold the textures of every Nitro 3D file,
loose or inside a container, one PNG per texture (`<file>/<texture>.png`).
A model's MDL0 material table lists, per material, the texture and the palette
it uses; a texture paired with exactly one palette that way, or a direct-colour
texture, is verified. One whose palette is matched by name only (`<name>_pl`),
is the only palette in the file, or has none (drawn as grey indices) is
unverified. The board-square textures `masu/masu.tximg` and
`masu/4_col_suji.tximg` are raw GX textures, not Nitro files. Byte 0 is the GX
texture format (`Tximg_LoadToVram` tests it for 5, the 4×4-compressed format,
and then also loads the index half). Bytes 1 and 2 are copied out with it;
read as GX size codes (8 << n) they give 256×256 and 256×64 at 4 bpp, which
is exactly the data size stored at +4. The texels follow at +8.
They are drawn with colours 0–15 of each `.txplt` that `MasuTex_Load` loads,
in `unverified/tex/masu/`, since which part of each palette a square uses is
not traced.

### Palettes come from the code

`tools/gfxrefs.py` finds every call that passes a constant graphics path, with
its other arguments. With `--dyn` it also lists sprite tiles whose path the
code builds at run time. Those come from functions that load a `.knch` with a
computed path to one constant engine and reference a string naming it:
* a path prefix (`/Other_scene/score/v128_score_tro_big_`, then
  `strcat` appends the rest),
* a printf format, or
* a table of path pointers.

Every file matching the prefix or format counts as loaded there.

Two more cases are resolved in the code listing itself:

* **Path builders** (`PATH_BUILDERS`): a function that sprintfs a path into
  the caller's stack buffer from constant arguments. The shop scene builds
  every path with `AvatarShop_MakeFilePath(obj, buf, kind, num, ext)` →
  `/Other_scene/shop/shop_{obj,bg}_NN{.icl,.isc,.icg,.knce,.knch}`. A load in
  the same straight-line block that is passed that buffer counts as a load
  of the built path. The format and string tables are read from the ROM.
* **Wrappers** (`WRAPPERS`): thin functions reported as the call they make,
  e.g. `Gfx_LoadObjPaletteFile(engine, path)` = the whole file to OBJ palette RAM
  of that engine. It resolves constants and the VRAM pointers that the SDK
getters return (`G2_GetBG1CharPtr` = main engine BG1, `G2S_…` = sub engine).
This covers all eight char-base getters, `G2_GetBG0CharPtr`–`G2_GetBG3CharPtr`
and `G2S_GetBG0CharPtr`–`G2S_GetBG3CharPtr`. `Bg_GetCharPtrByIndex(i)` dispatches to all eight
(0–3 main BG0–3, 4–7 sub BG0–3) and is resolved when `i` is a constant. A
constant added to a getter's result is kept as the tile set's byte offset
from the char base. For example, `chance.icg`, `info_my.icg` and `mark.icg` go
to main BG1 +0x6000, after the 0x6000-byte `sys_m_bg.icg`, so their maps
number tiles from 768.
From that, `assets.py` rebuilds, for each scene function, the palette RAM its
loads produce:

* `File_LoadTo` / `File_LoadRangeTo` / `File_LoadToMax` into `0x05000000–0x050007FF`
  (main BG, main OBJ, sub BG, sub OBJ).
* The extended palettes uploaded through the heap (see [icl.md](icl.md)).
  8bpp sprites in those scenes use extended slot `attr2 >> 12`.
* Heap palettes copied into palette RAM with `GX_LoadBGPltt` & co. (the
  board, see [icl.md](icl.md)).

Entries the code changes at run time (message windows, palette animations,
the board's player colours; see [icl.md](icl.md)) are then marked unknown in
every function of the writer's module and of every module whose code calls
the writer (directly or through other functions: the arm9 message box runs
inside ov00/ov01/ov02 scenes). This is coarser than the scene, so it can only
leave a file unverified, never colour it wrongly.

A file is drawn with the palette RAM of the function that loads it. When
that function loads none for the region, the first of these that applies is
used, and the manifest names it:

1. the one value its callers' loads give (`calls …`),
2. the one value the functions it calls give (`called by …`; the board's
   `MainBg_Setup` copies `sys_m_bg.icg` and calls
   `MainBg_LoadPalettes`, which copies `sys_bg.icl`),
3. the one value the other functions of its scene set-up give (`same scene
   set-up as …`: its callers two levels up and what those call),
4. the one value the functions of its module give that also load files
   from the drawn file's folder (`also loads files from …`),
5. the only function of its module that loads that region at all (`the
   only load of it in …`).

Any disagreement at a step stops the search, and the file is drawn with the
palette guessed from file names.

### BG control

`tools/gfxrefs.py` (`bg_controls`) evaluates every halfword store to a
BGxCNT register (`0x04000008`–`0E` main, `0x04001008`–`0E` sub) bit by bit
through the `ldrh`/`and`/`bic`/`orr` chain that builds it (the SDK macros
compile to `(reg & 0x43) | size << 14 | screen << 8 | colour << 7 | char << 2`).
A store whose colour and size bits are known gives, for BG0 and BG1 (always
text BGs in 2D):

* the colour depth (bit 7: 256 colours), and
* the BG size (bits 14–15), so the shape of a 2048-entry map (64×32 in
  32×32 blocks, or 32×64 row major).

BG2 and BG3 can be affine depending on the DISPCNT mode, which is not
traced, so their control values are not used. The value is taken from the
scene function, or from its callers when they all agree.

An 8bpp BG uses normal palette RAM (256 colours) unless BG extended
palettes are on (DISPCNT bit 30, set by `GX_SetBankForBGExtPltt` with a
non-zero bank, cleared by bank 0 and by `Vram_DisableAllBanks`, which disables
every bank). The extractor accepts:

* **off**: the module never maps a BG extended-palette bank, and the scene
  or a function up to two levels above it calls `Vram_DisableAndClearAll`/
  `Vram_DisableAllBanks` (e.g. the ending set-up `SceneEnding_SetupGfx`);
* **on**: the scene, a caller up to two levels up, or a function one of those
  calls maps a non-zero bank (the title set-up `SceneTitle_SetVramBanks` maps
  bank `0x10`). BG0/BG1 then use extended slot `bg` (`bg + 2` with BGxCNT
  bit 13), and a map entry's palette bits pick one of that slot's 16
  palettes of 256 colours.

A sprite is drawn with the palette RAM of the engine its `.knch` is loaded to
(`Knch_LoadToObjVram` engine argument: 1 = main, 2 = sub). When a function gets
the engine as a parameter, each call site that passes a constant counts
separately, with the caller as the scene. A BG map is drawn with
the palette RAM of the engine its tile set is loaded to.

When the loading function does not load that palette itself, the extractor
looks at the functions that call it. Palette RAM is shown once the scene's
set-up ends, so a caller's loads apply (e.g. `Result_ShowNewAvatarPart` calls the
result-avatar loader, then uploads `result_ava.icl` as the OBJ extended
palette). It uses them only if all callers that load that region agree. Only
when no caller loads it, it falls back to another function of the same module
that does, and only if exactly one qualifies or all candidates loading files
from the same folder give the same colours. Otherwise the palette is
"unknown".

Palette choices made at run time (an index computed from game state), the
scene and engine of sprites whose engine comes from a struct field
(`obj-scene`), palettes the code loads into one slot for a sprite
(`obj-palette`, e.g. the casino entrance logos, drawn once per palette the
code can pick), maps whose scene the call graph cannot show (`bg-scene`,
e.g. the ending pictures), and run-time colour writes (`runtime-colours`) are
listed in `config/asset_rules.txt`, one rule per case, each with the code that
proves it.

A run-time colour write makes those colours unknown in every function of the
writer's module, and in every module whose code calls it. When the call graph
shows that the writer only runs inside one scene, the rule may limit it to the
functions of that scene, by name prefix: `in=` on a `runtime-colours` rule,
or a `runtime-scope` rule for a writer that `gfxrefs.runtime_writes` traced.
Every scene loads its own palettes when it starts, so a write made in one
scene does not reach the next.

Sprites with embedded tiles never load a `.knch`. Their engine is the one
their VRAM is reserved on: `Knce_GetMaxCellObjBytes(knce, engine)` called with the
`.knce` just loaded from a constant path (`gfxrefs.embedded_reserves`). The first rule covers the Monster Colosseum monsters
(`ColosseumMonster_Create` loads `casi3_obj.icl[N*0x20:+0x20]` into OBJ palette slot
11+player and plays animation N).

### What "verified" requires

A sprite is verified when:

* its palette comes from the code (traced as above, or by a rule),
* every pixel uses a colour the code actually loads,
* 8bpp parts have a traced extended palette (otherwise it cannot be told
  whether ext-palette mode is on), and
* its tile unit has evidence (below).

A map is verified when:

* its palette comes from the code, and every pixel uses a loaded colour,
* its tile set is the only one the function loads, or a tile set whose name
  the map's name extends (`casi4_bg_u` → `casi4_bg_u0_0.isc`), or the only
  tile set loaded to the char base it is shown with (below),
* every traced copy of it lands on a BG of that engine that shows the char
  base the tile set was loaded to: the same BG, or a BG whose BGxCNT char
  base is proven equal (below); a copy to an untraced destination leaves
  this unproven,
* every map cell names a tile inside that tile set, counted from the
  offset it was loaded at (cells outside it are left blank and reported),
* it is a 32-wide screen (row-major, so the layout is certain), a screen
  whose shape the traced BGxCNT size gives, or a fragment whose width a
  copy routine in the code gives (below), and
* its colour depth comes from the traced BGxCNT of the BG it is shown on
  (for 8bpp, with the extended-palette evidence above), or, without one,
  the map does not look 8bpp (4bpp is assumed). BG2/BG3 control values
  are used only where the traced BG mode makes them text BGs (below).

Everything else goes to `unverified/`, with the reason in the manifest.
Colours the code never loads are drawn magenta (255, 0, 255). Note that some
of the game's own palettes also contain that colour in unused entries
(`casi2_bg_s.icl`). Tile sheets (`*.tiles.png`) show raw colour indices in
grey.

### Fragment widths

The rectangle copiers copy a heap map into a BG map's shadow buffer
(`0x021A0140 + 0x1000 * i`, i = 0–3 main BG0–3, 4–7 sub BG0–3), one row
of 0x40 bytes (32 entries) per tile row:

| function | arguments | width argument |
|---|---|---|
| `BgMap_CopyRect` | src, dst, w, h | w |
| `BgMap_CopyRectWithPalette` | src, palette, dst, w, h | w |
| `BgMap_CopyRectStride` | src, src width, dst, w, h | src width |
| `BgMap_CopyRectStrideWithPalette` | src, palette, src width, dst, w, h | src width |

When every traced copy of a heap map passes the same constant width, and
that width divides the map's entry count, the map is drawn at that width.
Otherwise the width stays a guess and the map stays unverified.

The destination decides the BG the map is shown on (`gfxrefs.dest_bg`).
It is resolved in three ways:

* **Constant**: a constant address.
* **Base plus offset**: a constant base plus a register offset
  (`add r1, r8, r1, lsl #1` with `r8` = a buffer address). The buffer that
  holds the base counts. A buffer is 0x1000 bytes, the largest map it holds,
  so a position in that map stays inside it.
* **Argument**: a destination passed in as an argument. It is resolved at
  every call site, and they must all agree.

When the straight-line trace fails, every definition of the register that
can reach the copy is followed back over the function's control flow
(`gfxrefs.reach_vals`: fall-through, branches to labels, conditional
writes, jump-table entries). All of them must name the same buffer.

### Where a map is shown: char bases and BG modes

A tile set is loaded through one BG's char pointer, but other BGs show it
too when their BGxCNT char base (bits 2–5) is the same. The extractor
collects every BGxCNT store that can change those bits
(`gfxrefs.char_bases`); stores that read the register, change only the
priority bits and write it back are left out. The char base of a BG in a
scene is the one value the stores near the scene's functions give (the
function, its callers two levels up, and what those call). If there are
none, it is the one value every store in the module, and in the arm9 code
it reaches, gives. Any disagreement leaves it unknown.

The BG mode (DISPCNT bits 0–2) decides whether BG2/BG3 are text BGs. The
main engine's is set by `GX_SetGraphicsMode(dispMode, bgMode, bg0_2d3d)`,
which writes `(DISPCNT & 0xFFF0FFF0) | dispMode << 16 | bgMode | bg0_2d3d << 3`. The sub engine's is set
by `GXS_SetGraphicsMode(mode)`. BG2 is a text BG in modes 0, 1 and 3, and
BG3 only in mode 0 ([GBATEK, DS BG modes](https://problemkaputt.de/gbatek-ds-video-bg-modes-control.htm)).
An 8bpp text BG2/BG3 uses extended palette slot 2/3. Bit 13 of BGxCNT
changes the slot only for BG0/BG1
([GBATEK, extended palettes](https://problemkaputt.de/gbatek-ds-video-extended-palettes.htm)).

Maps that no tile-set load pairs with are matched by char base. Every
traced copy must land on one engine. The candidates are the tile sets
loaded (in the copying module, or by arm9 code that module can run) to a
BG proven to share the destination's char base. Each candidate is placed
at its load offset. The map is drawn with the one candidate that holds
every tile it uses. If another candidate's tiles overlap those, the map
stays unverified and the manifest names the other loads. Example:
`Comm_DisconnectErrorScreen`, the full-screen communication-error screen (WiFiMsg 49: disconnected by a communication error), loads `lobby_bg_u.icg` to main BG1, where the
board keeps `sys_m_bg.icg`. Which one is in VRAM when a board window is
shown was not provable until `Comm_DisconnectErrorScreen` was found never to return
(below). Board windows are now paired with `sys_m_bg.icg`/`sys_s_bg.icg`.
They stay unverified: `info_all.icg` (the info screen) is also loaded over
the first 256 tiles, and most of their colours are ones the board rewrites
(player colours).

### Code that never returns, and pointer calls

`gfxrefs.never_returns` finds functions that control cannot leave. They
have no `pop`/`ldm` of pc, no `bx`, and no other write to pc except an
`add pc, pc, rX` jump table. Every branch goes to one of their own labels,
and the last instruction is an unconditional branch. Seven functions
qualify. One is `Comm_DisconnectErrorScreen`. ov00 reaches it
through `BoardLink_OnWifiCommError`/`E38`, two stubs that jump to it; ov00 hands
them to a method (vtable +0x64) of the object at `0x021BF238`. The scene
loads `lobby_bg_u.icg` and `atrade_bg_s.icg`, then loops forever. Its frame loop
only waits, reads input, and copies its own maps; no task runner runs board
code there. A tile set loaded inside such a function is therefore not a
candidate for a map that code outside it shows, when that function cannot
reach the map's copy routine.

Pointers in data are written as hex addresses or as symbols
(`.word MainBg_Setup`); both count. `gfxrefs.pointer_users(fn)`
lists the functions that load the address of a data block naming fn. A
function that takes that address can call fn or pass it on, for example to
register a scene with `Scene_SetNext`. So "module M can run arm9 function
F" follows direct calls and those users, up to 8 levels. A block that no
function loads makes F count as reachable from anywhere.

### Object fields

Many scenes keep a heap copy in a field of an object (`str r0, [obj,
#0x2e4]`). The object is a global passed as the first argument
(`AssetPanel_Load(0x02229D04, …)`). A field has a fixed address when
every direct call site of the function passes a known constant, or passes
on its own first argument, up the call chain. A function whose address is
in a data word that can be loaded with it (a pointer call) counts as
unresolved. Overlays sharing its address range are never loaded with it,
so their words are ignored.

### Sprite tile unit

A cell's tile number counts in units of 32 << the OBJ mapping mode (see
[knce.md](knce.md)), which the scene sets. The extractor does not trace that
yet. It picks the unit whose cells end exactly at the end of the tile data,
else the largest that fits. It accepts that choice as evidence only if:

* the tiles are embedded in the `.knce` (always 32-byte units, see
  [knce.md](knce.md)),
* the cells use only tile 0 (the unit does not matter),
* the unit matches the `v64_`/`v128_` file name, or
* the cells end exactly at the end of the tile data.

### Coverage

| | verified | unverified | palette guessed from file names | skipped |
|---|---:|---:|---:|---:|
| sprites (`.knce`, 241) | 186 | 31 | 24 | 0 |
| maps (`.isc`, 290) | 54 | 106 | 86 | 44 (no tile set) |

The 14 ending pictures (8bpp) are traced but stay unverified: they use
colours 64–67, which ov02's result-screen message windows rewrite, and the
module-wide marking cannot tell the ending apart from those screens.

Four maps were verified before the destination check and are not any
more. `kaiin_bg_2`, `score_bg_2_4_3u`, `shoki_sub_1` and `shoki_sub_2` are
copied to a BG whose char base is not proven equal to the tile set's.

The counts went down when run-time colour writes were added: files that use
those colours were verified before and are not any more. The remaining
sprites include embedded-tile sprites whose VRAM is reserved through a
struct or table (`trans_help`, `trans_winner`, …), the shop sprites (traced,
but their palettes do not fit yet), the chat and wifi icons. An `obj-scene` rule may give a printf-style path
(`trans_casi4_obj_c%02d.knce`); it covers every file that path can name.
