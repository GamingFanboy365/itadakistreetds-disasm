# Tour mode

[Wiki index](../README.md)

Ten tours, each of one or two stages. Overlay 1 holds the tables, all
indexed by tour (0–9) and stage (0–1):

| Table | Entry | Content | Read by |
|---|---|---|---|
| `0x02239092` | s16 at tour × 4 + stage × 2 | board index, −1 = no such stage | `Tour_SetupParkView` (→ +0x56) |
| `0x02239026` | u16 per board index | map id | `SceneTourMode_Update` (→ map id at +0x6C, read by `FreeSlot_SetupAndEnterBoard`) |
| `0x0223906A` | u16 at (tour × 2 + stage) × 2 | target amount | `SceneTourMode_Update` (→ board data +0x128) |
| `0x02239042` | s16 at (tour × 2 + stage) × 2 | placing needed: 0 優勝 *(1st)*, 1 ２位以上 *(Top 2)*, 2 ３位以上 *(Top 3)* | `SceneTourMode_Update` (→ board data +0x10C, shown by `BoardRulesPanel_Open` from the strings at `0x02222D5C` in overlay 0) |
| `0x022391FC` | 3 × u16 at (tour × 2 + stage) × 6 | opponent character ids | `Tour_SetupParkView` (actors, and a copy at `0x0224C438` +0x7C..+0x80 after the player's avatar 0x19 at +0x7A; `SceneTourMode_Update` seats the four players from that copy) |

Overlay 2 (the result screen) has its own copy of the placing table at
`0x021E3D16`; `Result_UpdateTourJudge` clears the stage when
`Result_GetPlayerRank` − 1 is no more than the entry.
`Result_BuildStageClearInfo` shows the condition on that screen: for entry
0 the string at `0x021E5928`, ステージクリア条件　　優勝 *(To clear: 1st place)*,
otherwise the string at `0x021E5944`, ステージクリア条件　%d位以上
*(To clear: top %d)*, with %d the entry + 1.
The sprite whose pointer is at `0x021E7380` +0xAC4 takes cell 0x14 when the
stage is cleared and 0x15 when it is not.

The tour names are TourMsg 267–276, in tour order. For a missing second
stage the tables hold target 0 and three スライム *(Slime)*.

| Tour | Name | Boards | Targets | Placing needed |
|---|---|---|---|---|
| 1 | [トロデーンで　遊んでーんツアー *(The Trodain Playtime Tour)*](01_tour.md) | [トロデーン城 (Castle Trodain)](../boards/07_castle_trodain.md) | 12000 G | ３位以上 *(Top 3)* |
| 2 | [ヨッシーの　ワクワクおさんぽツアー *(Yoshi's Exciting Stroll Tour)*](02_tour.md) | [ヨッシーアイランド (Yoshi's Island)](../boards/01_yoshi_s_island.md) | 15000 G | ３位以上 *(Top 3)* |
| 3 | [どきどき！　ホラーアドベンチャーツアー *(Thrills! Horror Adventure Tour)*](03_tour.md) | [幽霊船 (Ghost Ship)](../boards/13_ghost_ship.md) → [魔神像 (Colossus)](../boards/10_colossus.md) | 12000 G → 15000 G | ２位以上 *(Top 2)* → ２位以上 *(Top 2)* |
| 4 | [にいさんとの思い出　キノコ王国一周ツアー *(Mushroom Kingdom Memories Tour)*](04_tour.md) | [マリオサーキット (Mario Circuit)](../boards/05_mario_circuit.md) → [ピーチ城 (Peach's Castle)](../boards/06_peach_s_castle.md) | 12000 G → 15000 G | ２位以上 *(Top 2)* → ２位以上 *(Top 2)* |
| 5 | [メロメロ！　美人だらけのいたストツアー *(Smitten! The Beauties' Tour)*](05_tour.md) | [死の火山 (Mt. Magmageddon)](../boards/08_mt_magmageddon.md) → [スラバッカ島 (Slimenia)](../boards/12_slimenia.md) | 15000 G → 20000 G | ２位以上 *(Top 2)* → 優勝 *(1st)* |
| 6 | [大天才！　ワリオ様のパワフルいただきツアー *(Genius! Great Wario's Power Tour)*](06_tour.md) | [マリオスタジアム (Mario Stadium)](../boards/00_mario_stadium.md) → [ドルピックタウン (Delfino Plaza)](../boards/04_delfino_plaza.md) | 15000 G → 20000 G | ２位以上 *(Top 2)* → 優勝 *(1st)* |
| 7 | [いっしょに　たんけん！　お宝はっくつツアー *(Let's Explore! Treasure Hunt Tour)*](07_tour.md) | [トロデーン城 (Castle Trodain)](../boards/07_castle_trodain.md) → [カンダタ遺跡 (Robbin' Hood Ruins)](../boards/11_robbin_hood_ruins.md) | 17000 G → 22000 G | 優勝 *(1st)* → 優勝 *(1st)* |
| 8 | [ふたたびぼうけんへ！　伝説のヒーローツアー *(Off Again! Legendary Hero Tour)*](08_tour.md) | [ヨッシーアイランド (Yoshi's Island)](../boards/01_yoshi_s_island.md) → [スーパーマリオブラザーズ (Super Mario Bros.)](../boards/03_super_mario_bros.md) | 18000 G → 22000 G | 優勝 *(1st)* → 優勝 *(1st)* |
| 9 | [いざ伝説の地へ…　ロトの勇者たいけんツアー *(To Legend's Land! Erdrick Tour)*](09_tour.md) | [アレフガルド (Alefgard)](../boards/09_alefgard.md) | 25000 G | 優勝 *(1st)* |
| 10 | [決戦クッパ城！　いたスト王座決定戦 *(Bowser's Castle! Title Showdown)*](10_tour.md) | [クッパ城 (Bowser's Castle)](../boards/02_bowser_s_castle.md) | 25000 G | 優勝 *(1st)* |

## Rewards and unlocks

When a stage is cleared for the first time, the result screen gives, in this
order: a new opponent for Free Play (table `0x021E5464`, TourMsg 191 +
`0x021E47C4`[stage]), a new board (table `0x021E548C`, TourMsg 205 +
`0x021E47EC`[stage]), two avatar parts (table `0x021E5554`, TourMsg 215 +
tour × 2 and the next one; `GameData_AddAvatarItem`), and new tours or
features (`Result_ShowTourUnlock`, `Result_UpdateTourUnlock`). All tables
are in overlay 2 and indexed by tour × 2 + stage; 0xFF means none.
`Result_IsStageUncleared` tests the clear bits, and a stage cleared again
gives only its avatar parts.

| Tour | Stage | New opponent | New board | Avatar parts | Opens |
|---|---|---|---|---|---|
| 1 | 1 | [ももんじゃ (Platypunk)](../characters/09_platypunk.md) |  | スライムマスク *(Slime Mask)*, スライムスーツ *(Slime Suit)* | [Tour 2](02_tour.md) |
| 2 | 1 | [ルイージ (Luigi)](../characters/12_luigi.md) |  | ヨッシーキャップ *(Yoshi Cap)*, ヨッシースーツ *(Yoshi Suit)* | [Tour 3](03_tour.md), [Tour 4](04_tour.md) |
| 3 | 1 | [ドンキーコング (Donkey Kong)](../characters/18_donkey_kong.md) |  |  |  |
| 3 | 2 | [アリーナ (Alena)](../characters/02_alena.md) | [魔神像 (Colossus)](../boards/10_colossus.md) | あらくれマスク *(Toughie Mask)*, あらくれボディ *(Toughie Body)* | with [Tour 4](04_tour.md) cleared: [Tour 5](05_tour.md), [Tour 6](06_tour.md), costume shop lineup (TourMsg 264) |
| 4 | 1 | [キャサリン (Birdo)](../characters/21_birdo.md) |  |  |  |
| 4 | 2 | [ワリオ (Wario)](../characters/17_wario.md) | [ピーチ城 (Peach's Castle)](../boards/06_peach_s_castle.md) | ヘイホーマスク *(Shy Guy Mask)*, ヘイホーの服 *(Shy Guy Outfit)* | with [Tour 3](03_tour.md) cleared: [Tour 5](05_tour.md), [Tour 6](06_tour.md), costume shop lineup (TourMsg 264) |
| 5 | 1 | [デイジー (Daisy)](../characters/14_daisy.md) | [死の火山 (Mt. Magmageddon)](../boards/08_mt_magmageddon.md) |  |  |
| 5 | 2 | [ビアンカ (Bianca)](../characters/04_bianca.md) | [スラバッカ島 (Slimenia)](../boards/12_slimenia.md) | うさみみバンド *(Bunny Ears)*, バニースーツ *(Bunny Suit)* | with [Tour 6](06_tour.md) cleared: [Tour 7](07_tour.md), [Tour 8](08_tour.md), 空き地モード *(Vacant)* rule (TourMsg 265) |
| 6 | 1 | [ハッサン (Carver)](../characters/08_hassan.md) | [マリオスタジアム (Mario Stadium)](../boards/00_mario_stadium.md) |  |  |
| 6 | 2 | [ワルイージ (Waluigi)](../characters/19_waluigi.md) | [ドルピックタウン (Delfino Plaza)](../boards/04_delfino_plaza.md) | ほうだいヘッド *(Bill Blaster Head)*, キラースーツ *(Bullet Bill Suit)* | with [Tour 5](05_tour.md) cleared: [Tour 7](07_tour.md), [Tour 8](08_tour.md), 空き地モード *(Vacant)* rule (TourMsg 265) |
| 7 | 1 |  |  |  |  |
| 7 | 2 | [ククール (Angelo)](../characters/07_angelo.md) | [カンダタ遺跡 (Robbin' Hood Ruins)](../boards/11_robbin_hood_ruins.md) | モリーヘア *(Morrie's Hair)*, モリーの服 *(Morrie's Outfit)* | with [Tour 8](08_tour.md) cleared: [Tour 9](09_tour.md), costume shop lineup (TourMsg 264) |
| 8 | 1 |  |  |  |  |
| 8 | 2 | [ゼシカ (Jessica)](../characters/06_jessica.md) | [スーパーマリオブラザーズ (Super Mario Bros.)](../boards/03_super_mario_bros.md) | パックンフラワー *(Piranha Plant)*, 土管スーツ *(Warp Pipe Suit)* | with [Tour 7](07_tour.md) cleared: [Tour 9](09_tour.md), costume shop lineup (TourMsg 264) |
| 9 | 1 | [りゅうおう (Dragonlord)](../characters/00_dragonlord.md) | [アレフガルド (Alefgard)](../boards/09_alefgard.md) | ロトのかぶと *(Erdrick's Helmet)*, ロトのよろい *(Erdrick Armour)* | [Tour 10](10_tour.md) |
| 10 | 1 | [クッパ (Bowser)](../characters/16_bowser.md) | [クッパ城 (Bowser's Castle)](../boards/02_bowser_s_castle.md) | クッパキャップ *(Bowser Cap)*, クッパスーツ *(Bowser Suit)* | costume shop lineup (TourMsg 264), BGM collection (TourMsg 266) |

No stage opens these boards: [ヨッシーアイランド (Yoshi's Island)](../boards/01_yoshi_s_island.md), [マリオサーキット (Mario Circuit)](../boards/05_mario_circuit.md), [トロデーン城 (Castle Trodain)](../boards/07_castle_trodain.md), [幽霊船 (Ghost Ship)](../boards/13_ghost_ship.md).

No stage opens these characters: [プリン (Princessa)](../characters/01_pudding.md), [クリフト (Kiryl)](../characters/03_kiryl.md), [ヤンガス (Yangus)](../characters/05_yangus.md), [スライム (Slime)](../characters/10_slime.md), [マリオ (Mario)](../characters/11_mario.md), [ピーチ (Peach)](../characters/13_peach.md), [ヨッシー (Yoshi)](../characters/15_yoshi.md), [キノピオ (Toad)](../characters/20_toad.md).

## Sources

- The ROM, at the addresses above.
