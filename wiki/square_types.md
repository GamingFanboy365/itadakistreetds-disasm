# Square types

[Wiki index](../README.md)

Each square record holds a type byte (see [formats/board.md](../docs/formats/board.md)).
`SquareType_GetLabel` (`0x020346A0`) returns the 8-byte entry for a type from
the table at `0x020B68F0`: a UTF-16 label and a second word whose use has not
been traced. Two types get a different label depending on the board:

- Type 15 (0xF) uses entry 21 (0x15, 土管 *(Warp Pipe)*) on maps 0–6 and map 14, and its own
  entry on maps 7–13.
- Type 17 (0x11) uses entry 22 or 23 (0x16 / 0x17, both 火山噴火スイッチ *(Eruption Switch)*) on map 8,
  23 when board data +0x1C0 is 1, else 22.

`Square_InitFromMapData` also turns type 10 (0xA, カジノ *(Arcade)*) into 5 (ラッキー *(Boon)*) when
the u16 at board data +0x10A (`0x021BA72E`) is 5; what sets that value has
not been traced.

| Type | Label in the ROM | Second word | Boards (squares) |
|---|---|---|---|
| 0 (0x0) | スペード *(Spade)* | 8331 | [0](boards/00_mario_stadium.md) (1), [1](boards/01_yoshi_s_island.md) (1), [2](boards/02_bowser_s_castle.md) (1), [3](boards/03_super_mario_bros.md) (1), [4](boards/04_delfino_plaza.md) (1), [5](boards/05_mario_circuit.md) (1), [6](boards/06_peach_s_castle.md) (2), [7](boards/07_castle_trodain.md) (1), [8](boards/08_mt_magmageddon.md) (2), [9](boards/09_alefgard.md) (3), [10](boards/10_colossus.md) (2), [11](boards/11_robbin_hood_ruins.md) (2), [12](boards/12_slimenia.md) (2), [13](boards/13_ghost_ship.md) (1), [14](boards/14_tutorial.md) (1) |
| 1 (0x1) | ハート *(Heart)* | 8332 | [0](boards/00_mario_stadium.md) (1), [1](boards/01_yoshi_s_island.md) (1), [2](boards/02_bowser_s_castle.md) (1), [3](boards/03_super_mario_bros.md) (1), [4](boards/04_delfino_plaza.md) (1), [5](boards/05_mario_circuit.md) (1), [6](boards/06_peach_s_castle.md) (2), [7](boards/07_castle_trodain.md) (1), [8](boards/08_mt_magmageddon.md) (2), [9](boards/09_alefgard.md) (3), [10](boards/10_colossus.md) (2), [11](boards/11_robbin_hood_ruins.md) (2), [12](boards/12_slimenia.md) (2), [13](boards/13_ghost_ship.md) (1), [14](boards/14_tutorial.md) (1) |
| 2 (0x2) | ダイヤ *(Diamond)* | 8333 | [0](boards/00_mario_stadium.md) (1), [1](boards/01_yoshi_s_island.md) (1), [2](boards/02_bowser_s_castle.md) (1), [3](boards/03_super_mario_bros.md) (1), [4](boards/04_delfino_plaza.md) (1), [5](boards/05_mario_circuit.md) (1), [6](boards/06_peach_s_castle.md) (2), [7](boards/07_castle_trodain.md) (1), [8](boards/08_mt_magmageddon.md) (2), [9](boards/09_alefgard.md) (3), [10](boards/10_colossus.md) (2), [11](boards/11_robbin_hood_ruins.md) (2), [12](boards/12_slimenia.md) (2), [13](boards/13_ghost_ship.md) (1), [14](boards/14_tutorial.md) (1) |
| 3 (0x3) | クローバー *(Club)* | 8334 | [0](boards/00_mario_stadium.md) (1), [1](boards/01_yoshi_s_island.md) (1), [2](boards/02_bowser_s_castle.md) (1), [3](boards/03_super_mario_bros.md) (1), [4](boards/04_delfino_plaza.md) (1), [5](boards/05_mario_circuit.md) (1), [6](boards/06_peach_s_castle.md) (2), [7](boards/07_castle_trodain.md) (1), [8](boards/08_mt_magmageddon.md) (2), [9](boards/09_alefgard.md) (3), [10](boards/10_colossus.md) (2), [11](boards/11_robbin_hood_ruins.md) (2), [12](boards/12_slimenia.md) (2), [13](boards/13_ghost_ship.md) (1), [14](boards/14_tutorial.md) (1) |
| 4 (0x4) | 変わるマーク *(Change-of-suit)* | 8335 | [2](boards/02_bowser_s_castle.md) (2) |
| 5 (0x5) | ラッキー *(Boon)* | 8336 | [0](boards/00_mario_stadium.md) (1), [1](boards/01_yoshi_s_island.md) (1), [2](boards/02_bowser_s_castle.md) (4), [3](boards/03_super_mario_bros.md) (1), [4](boards/04_delfino_plaza.md) (1), [5](boards/05_mario_circuit.md) (1), [7](boards/07_castle_trodain.md) (1), [8](boards/08_mt_magmageddon.md) (1), [9](boards/09_alefgard.md) (1), [12](boards/12_slimenia.md) (1), [13](boards/13_ghost_ship.md) (1), [14](boards/14_tutorial.md) (1) |
| 6 (0x6) | 超ラッキー *(Boom)* | 8349 | [3](boards/03_super_mario_bros.md) (1), [4](boards/04_delfino_plaza.md) (1), [6](boards/06_peach_s_castle.md) (1), [9](boards/09_alefgard.md) (1), [10](boards/10_colossus.md) (1), [12](boards/12_slimenia.md) (1) |
| 7 (0x7) | チャンスカード *(Venture)* | 8338 | [0](boards/00_mario_stadium.md) (3), [1](boards/01_yoshi_s_island.md) (1), [3](boards/03_super_mario_bros.md) (2), [4](boards/04_delfino_plaza.md) (3), [5](boards/05_mario_circuit.md) (3), [6](boards/06_peach_s_castle.md) (1), [7](boards/07_castle_trodain.md) (1), [8](boards/08_mt_magmageddon.md) (1), [9](boards/09_alefgard.md) (4), [10](boards/10_colossus.md) (1), [11](boards/11_robbin_hood_ruins.md) (1), [12](boards/12_slimenia.md) (2), [13](boards/13_ghost_ship.md) (1), [14](boards/14_tutorial.md) (1) |
| 8 (0x8) | 休日 *(Take-a-break)* | 8337 | [0](boards/00_mario_stadium.md) (1), [1](boards/01_yoshi_s_island.md) (1), [2](boards/02_bowser_s_castle.md) (2), [3](boards/03_super_mario_bros.md) (1), [4](boards/04_delfino_plaza.md) (1), [5](boards/05_mario_circuit.md) (1), [6](boards/06_peach_s_castle.md) (2), [7](boards/07_castle_trodain.md) (1), [8](boards/08_mt_magmageddon.md) (1), [9](boards/09_alefgard.md) (2), [10](boards/10_colossus.md) (1), [11](boards/11_robbin_hood_ruins.md) (1), [12](boards/12_slimenia.md) (1), [13](boards/13_ghost_ship.md) (1), [14](boards/14_tutorial.md) (1) |
| 9 (0x9) | ぎんこう *(Bank)* | 8330 | [0](boards/00_mario_stadium.md) (1), [1](boards/01_yoshi_s_island.md) (1), [2](boards/02_bowser_s_castle.md) (1), [3](boards/03_super_mario_bros.md) (1), [4](boards/04_delfino_plaza.md) (1), [5](boards/05_mario_circuit.md) (1), [6](boards/06_peach_s_castle.md) (1), [7](boards/07_castle_trodain.md) (1), [8](boards/08_mt_magmageddon.md) (1), [9](boards/09_alefgard.md) (1), [10](boards/10_colossus.md) (1), [11](boards/11_robbin_hood_ruins.md) (1), [12](boards/12_slimenia.md) (1), [13](boards/13_ghost_ship.md) (1), [14](boards/14_tutorial.md) (1) |
| 10 (0xA) | カジノ *(Arcade)* | 8342 | [0](boards/00_mario_stadium.md) (1), [1](boards/01_yoshi_s_island.md) (1), [2](boards/02_bowser_s_castle.md) (1), [3](boards/03_super_mario_bros.md) (1), [4](boards/04_delfino_plaza.md) (1), [5](boards/05_mario_circuit.md) (1), [6](boards/06_peach_s_castle.md) (1), [7](boards/07_castle_trodain.md) (1), [8](boards/08_mt_magmageddon.md) (1), [9](boards/09_alefgard.md) (1), [12](boards/12_slimenia.md) (1), [13](boards/13_ghost_ship.md) (1), [14](boards/14_tutorial.md) (1) |
| 11 (0xB) | お店 *(Shop)* | 0 | [0](boards/00_mario_stadium.md) (24), [1](boards/01_yoshi_s_island.md) (24), [2](boards/02_bowser_s_castle.md) (31), [3](boards/03_super_mario_bros.md) (36), [4](boards/04_delfino_plaza.md) (32), [5](boards/05_mario_circuit.md) (28), [6](boards/06_peach_s_castle.md) (34), [7](boards/07_castle_trodain.md) (20), [8](boards/08_mt_magmageddon.md) (27), [9](boards/09_alefgard.md) (40), [10](boards/10_colossus.md) (40), [11](boards/11_robbin_hood_ruins.md) (28), [12](boards/12_slimenia.md) (36), [13](boards/13_ghost_ship.md) (24), [14](boards/14_tutorial.md) (19) |
| 12 (0xC) | 空き地 *(Vacant Plot)* | 0 | [2](boards/02_bowser_s_castle.md) (7), [4](boards/04_delfino_plaza.md) (2), [6](boards/06_peach_s_castle.md) (2), [8](boards/08_mt_magmageddon.md) (5), [9](boards/09_alefgard.md) (4), [11](boards/11_robbin_hood_ruins.md) (2), [12](boards/12_slimenia.md) (1), [14](boards/14_tutorial.md) (1) |
| 13 (0xD) | 株屋 *(Stockbroker)* | 8339 | [0](boards/00_mario_stadium.md) (1), [12](boards/12_slimenia.md) (2), [14](boards/14_tutorial.md) (1) |
| 14 (0xE) | ダイス *(Roll-on)* | 8341 | [0](boards/00_mario_stadium.md) (2), [1](boards/01_yoshi_s_island.md) (1), [3](boards/03_super_mario_bros.md) (1), [4](boards/04_delfino_plaza.md) (2), [5](boards/05_mario_circuit.md) (1), [6](boards/06_peach_s_castle.md) (1), [9](boards/09_alefgard.md) (1), [10](boards/10_colossus.md) (1), [11](boards/11_robbin_hood_ruins.md) (1), [12](boards/12_slimenia.md) (2), [13](boards/13_ghost_ship.md) (1) |
| 15 (0xF) | 旅の扉 *(Backstreet)* | 8340 | [6](boards/06_peach_s_castle.md) (4), [8](boards/08_mt_magmageddon.md) (6), [9](boards/09_alefgard.md) (6), [10](boards/10_colossus.md) (6), [11](boards/11_robbin_hood_ruins.md) (2), [12](boards/12_slimenia.md) (4) |
| 16 (0x10) | (empty) | 0 | — |
| 17 (0x11) | 変形スイッチ *(Switch)* | 8343 | [6](boards/06_peach_s_castle.md) (4), [8](boards/08_mt_magmageddon.md) (4), [11](boards/11_robbin_hood_ruins.md) (3) |
| 18 (0x12) | ようがんまじん *(Magmalice)* | 8345 | [8](boards/08_mt_magmageddon.md) (4) |
| 19 (0x13) | 大砲 *(Cannon)* | 8346 | [4](boards/04_delfino_plaza.md) (2), [9](boards/09_alefgard.md) (2), [10](boards/10_colossus.md) (1), [11](boards/11_robbin_hood_ruins.md) (2), [12](boards/12_slimenia.md) (1) |
| 20 (0x14) | 扉 *(Door)* | 8347 | [2](boards/02_bowser_s_castle.md) (5) |
| 21 (0x15) | 土管 *(Warp Pipe)* | 8348 | label entry only (see above) |
| 22 (0x16) | 火山噴火スイッチ *(Eruption Switch)* | 8344 | label entry only (see above) |
| 23 (0x17) | 火山噴火スイッチ *(Eruption Switch)* | 8352 | label entry only (see above) |

The board numbers are map ids; the count in brackets is how many squares of
that type the board has. Type 16 (0x10) has an empty label and no board uses it.
