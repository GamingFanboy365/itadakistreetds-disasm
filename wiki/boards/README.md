# Boards

[Wiki index](../README.md)

Fifteen boards are in the map table at `0x020BD770` (map ids 0–14, data in
overlays 4–18), and overlay 19 holds a sixteenth, unnamed map. The map
select screen lists 14 of them, in the order of the table at `0x0223524A`
in overlay 1: maps 7, 13, 10, 8, 12, 11, 9, 1, 5, 6, 0, 4, 3, 2. Map 14 is the board of the rule
tutorials ([its page](14_tutorial.md)).

Every figure below is read from the map header (field layout in
[formats/board.md](../../docs/formats/board.md)); `make assets` writes the full
square and link data of each board to `build/assets/boards/` from your ROM.

| Map | Board | Series | Districts | Squares | Default target | Starting cash | Salary | Dice |
|---|---|---|---|---|---|---|---|---|
| 0 | [マリオスタジアム (Mario Stadium)](00_mario_stadium.md) | Super Mario | 6 | 38 | 13000 G | 1500 G | 250 G + 150 G per level above 1 | 1–7 |
| 1 | [ヨッシーアイランド (Yoshi's Island)](01_yoshi_s_island.md) | Super Mario | 6 | 34 | 12000 G | 1200 G | 300 G + 100 G per level above 1 | 1–6 |
| 2 | [クッパ城 (Bowser's Castle)](02_bowser_s_castle.md) | Super Mario | 8 | 57 | 20000 G | 1500 G | 300 G + 150 G per level above 1 | 1–6 |
| 3 | [スーパーマリオブラザーズ (Super Mario Bros.)](03_super_mario_bros.md) | Super Mario | 9 | 48 | 18000 G | 1800 G | 250 G + 150 G per level above 1 | 1–7 |
| 4 | [ドルピックタウン (Delfino Plaza)](04_delfino_plaza.md) | Super Mario | 8 | 50 | 20000 G | 2000 G | 300 G + 150 G per level above 1 | 1–7 |
| 5 | [マリオサーキット (Mario Circuit)](05_mario_circuit.md) | Super Mario | 7 | 40 | 18000 G | 1800 G | 250 G + 150 G per level above 1 | 1–6 |
| 6 | [ピーチ城 (Peach's Castle)](06_peach_s_castle.md) | Super Mario | 8 | 59 | 20000 G | 2000 G | 300 G + 150 G per level above 1 | 1–6 |
| 7 | [トロデーン城 (Castle Trodain)](07_castle_trodain.md) | Dragon Quest | 5 | 29 | 10000 G | 1200 G | 300 G + 100 G per level above 1 | 1–6 |
| 8 | [死の火山 (Mt. Magmageddon)](08_mt_magmageddon.md) | Dragon Quest | 8 | 59 | 20000 G | 2000 G | 250 G + 150 G per level above 1 | 1–7 |
| 9 | [アレフガルド (Alefgard)](09_alefgard.md) | Dragon Quest | 11 | 75 | 20000 G | 1800 G | 300 G + 200 G per level above 1 | 1–7 |
| 10 | [魔神像 (Colossus)](10_colossus.md) | Dragon Quest | 10 | 60 | 20000 G | 2000 G | 300 G + 150 G per level above 1 | 1–7 |
| 11 | [カンダタ遺跡 (Robbin' Hood Ruins)](11_robbin_hood_ruins.md) | Dragon Quest | 7 | 49 | 16000 G | 1600 G | 300 G + 150 G per level above 1 | 1–6 |
| 12 | [スラバッカ島 (Slimenia)](12_slimenia.md) | Dragon Quest | 9 | 61 | 20000 G | 2000 G | 300 G + 150 G per level above 1 | 1–7 |
| 13 | [幽霊船 (Ghost Ship)](13_ghost_ship.md) | Dragon Quest | 6 | 34 | 13000 G | 1300 G | 250 G + 150 G per level above 1 | 1–7 |
| 14 | [スーパーキノコ *(Super Mushroom)*](14_tutorial.md) | — | 5 | 30 | 15000 G | 1500 G | 300 G + 300 G per level above 1 | 1–6 |
| — | [Overlay 19 map (no name)](ov19_unnamed.md) | — | 6 | 34 | 20000 G | 2000 G | 500 G + 100 G per level above 1 | 1–6 |

## Fields

- **Default target**: header +0x34. `ScenePark_Update` copies it to the
  target amount (board data +0x128) after loading the board; the map select screen prints it
  as `%dG` (`MapSelect_PrintMapValue`). Rule settings, tour mode and the
  wireless/download modes set the target their own way.
- **Salary**: header +0x40 and +0x44. `Player_CalcPrizeMoney` pays
  +0x40, plus +0x44 × (level − 1), plus the player's total shop value / 10.
- **Dice**: header +0x38; `Dice_SetValue` rolls 1 to this value
  (((LCG >> 16) × max) >> 16) + 1.
- **Starting cash**: header +0x3C, passed to `Player_Init`.
- **Districts / squares**: a district's squares include its vacant plots (空き地 *(Vacant Plot)*).

## Sources

- The ROM (map headers, the map select table) — see the code references above.
