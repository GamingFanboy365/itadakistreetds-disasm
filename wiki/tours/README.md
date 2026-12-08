# Tour mode

[Wiki index](../README.md)

Ten tours, each of one or two stages. Overlay 1 holds the tables, all
indexed by tour (0–9) and stage (0–1):

| Table | Entry | Content | Read by |
|---|---|---|---|
| `0x02239092` | s16 at tour × 4 + stage × 2 | board index, −1 = no such stage | `Tour_SetupParkView` (→ +0x56) |
| `0x02239026` | u16 per board index | map id | `SceneTourMode_Update` (→ map id at +0x6C, read by `FreeSlot_SetupAndEnterBoard`) |
| `0x0223906A` | u16 at (tour × 2 + stage) × 2 | target amount | `SceneTourMode_Update` (→ board data +0x128) |
| `0x022391FC` | 3 × u16 at (tour × 2 + stage) × 6 | opponent character ids | `Tour_SetupParkView` (actors, and a copy at `0x0224C438` +0x7C..+0x80 after the player's avatar 0x19 at +0x7A; `SceneTourMode_Update` seats the four players from that copy) |

The tour names are TourMsg 267–276, in tour order. For a missing second
stage the tables hold target 0 and three スライム.

| Tour | Name | Boards | Targets |
|---|---|---|---|
| 1 | [トロデーンで　遊んでーんツアー](01_tour.md) | [トロデーン城 (Castle Trodain)](../boards/07_castle_trodain.md) | 12000 G |
| 2 | [ヨッシーの　ワクワクおさんぽツアー](02_tour.md) | [ヨッシーアイランド (Yoshi's Island)](../boards/01_yoshi_s_island.md) | 15000 G |
| 3 | [どきどき！　ホラーアドベンチャーツアー](03_tour.md) | [幽霊船 (Ghost Ship)](../boards/13_ghost_ship.md) → [魔神像 (Colossus)](../boards/10_colossus.md) | 12000 G → 15000 G |
| 4 | [にいさんとの思い出　キノコ王国一周ツアー](04_tour.md) | [マリオサーキット (Mario Circuit)](../boards/05_mario_circuit.md) → [ピーチ城 (Peach's Castle)](../boards/06_peach_s_castle.md) | 12000 G → 15000 G |
| 5 | [メロメロ！　美人だらけのいたストツアー](05_tour.md) | [死の火山 (Mt. Magmageddon)](../boards/08_mt_magmageddon.md) → [スラバッカ島 (Slimenia)](../boards/12_slimenia.md) | 15000 G → 20000 G |
| 6 | [大天才！　ワリオ様のパワフルいただきツアー](06_tour.md) | [マリオスタジアム (Mario Stadium)](../boards/00_mario_stadium.md) → [ドルピックタウン (Delfino Plaza)](../boards/04_delfino_plaza.md) | 15000 G → 20000 G |
| 7 | [いっしょに　たんけん！　お宝はっくつツアー](07_tour.md) | [トロデーン城 (Castle Trodain)](../boards/07_castle_trodain.md) → [カンダタ遺跡 (Robbin' Hood Ruins)](../boards/11_robbin_hood_ruins.md) | 17000 G → 22000 G |
| 8 | [ふたたびぼうけんへ！　伝説のヒーローツアー](08_tour.md) | [ヨッシーアイランド (Yoshi's Island)](../boards/01_yoshi_s_island.md) → [スーパーマリオブラザーズ (Super Mario Bros.)](../boards/03_super_mario_bros.md) | 18000 G → 22000 G |
| 9 | [いざ伝説の地へ…　ロトの勇者たいけんツアー](09_tour.md) | [アレフガルド (Alefgard)](../boards/09_alefgard.md) | 25000 G |
| 10 | [決戦クッパ城！　いたスト王座決定戦](10_tour.md) | [クッパ城 (Bowser's Castle)](../boards/02_bowser_s_castle.md) | 25000 G |

## Sources

- The ROM, at the addresses above.
