# Home districts

[Wiki index](README.md)

Each of the 22 opponents has one district they feel at home in. The game never tells you which. It only shows in two lines they can say:

- when they buy their first shop there (talk slot 331), and
- when they own every square of it (talk slot 330).

| Character | Home district | Board |
|---|---|---|
| [Dragonlord](characters/00_dragonlord.md) | りゅうおうの城 [Charlock Castle](districts/09_alefgard.md#りゅうおうの城-charlock-castle) | [Alefgard](boards/09_alefgard.md) |
| [Princessa](characters/01_pudding.md) | ロトの洞くつ [Erdrick's Hollow](districts/09_alefgard.md#ロトの洞くつ-erdricks-hollow) | [Alefgard](boards/09_alefgard.md) |
| [Alena](characters/02_alena.md) | あたま [Head](districts/10_colossus.md#あたま-head) | [Colossus](boards/10_colossus.md) |
| [Kiryl](characters/03_kiryl.md) | 小さなメダル [Mini Medal](districts/11_robbin_hood_ruins.md#小さなメダル-mini-medal) | [Robbin' Hood Ruins](boards/11_robbin_hood_ruins.md) |
| [Bianca](characters/04_bianca.md) | 炎のリング [Circle of Fire](districts/08_mt_magmageddon.md#炎のリング-circle-of-fire) | [Mt. Magmageddon](boards/08_mt_magmageddon.md) |
| [Yangus](characters/05_yangus.md) | パルミド [Pickham](districts/07_castle_trodain.md#パルミド-pickham) | [Castle Trodain](boards/07_castle_trodain.md) |
| [Jessica](characters/06_jessica.md) | リーザス [Alexandria](districts/07_castle_trodain.md#リーザス-alexandria) | [Castle Trodain](boards/07_castle_trodain.md) |
| [Angelo](characters/07_angelo.md) | アスカンタ [Ascantha](districts/07_castle_trodain.md#アスカンタ-ascantha) | [Castle Trodain](boards/07_castle_trodain.md) |
| [Carver](characters/08_hassan.md) | 炎の爪 [Fire Claw](districts/08_mt_magmageddon.md#炎の爪-fire-claw) | [Mt. Magmageddon](boards/08_mt_magmageddon.md) |
| [Platypunk](characters/09_platypunk.md) | しっぽ団 [Plob](districts/12_slimenia.md#しっぽ団-plob) | [Slimenia](boards/12_slimenia.md) |
| [Slime](characters/10_slime.md) | スーランの町 [Boingburg](districts/12_slimenia.md#スーランの町-boingburg) | [Slimenia](boards/12_slimenia.md) |
| [Mario](characters/11_mario.md) | ＷＯＲＬＤ１ [World 1](districts/03_super_mario_bros.md#world-1) | [Super Mario Bros.](boards/03_super_mario_bros.md) |
| [Luigi](characters/12_luigi.md) | ＷＯＲＬＤ９ [World 9](districts/03_super_mario_bros.md#world-9) | [Super Mario Bros.](boards/03_super_mario_bros.md) |
| [Peach](characters/13_peach.md) | ピーチのへや [Peach's Room](districts/06_peach_s_castle.md#ピーチのへや-peachs-room) | [Peach's Castle](boards/06_peach_s_castle.md) |
| [Daisy](characters/14_daisy.md) | ストレート [Straight](districts/05_mario_circuit.md#ストレート-straight) | [Mario Circuit](boards/05_mario_circuit.md) |
| [Yoshi](characters/15_yoshi.md) | みどりヨッシー [Green Yoshi](districts/01_yoshi_s_island.md#みどりヨッシー-green-yoshi) | [Yoshi's Island](boards/01_yoshi_s_island.md) |
| [Bowser](characters/16_bowser.md) | ノコノコ [Koopa Troopa](districts/02_bowser_s_castle.md#ノコノコ-koopa-troopa) | [Bowser's Castle](boards/02_bowser_s_castle.md) |
| [Wario](characters/17_wario.md) | シレナビーチ [Sirena Beach](districts/04_delfino_plaza.md#シレナビーチ-sirena-beach) | [Delfino Plaza](boards/04_delfino_plaza.md) |
| [Donkey Kong](characters/18_donkey_kong.md) | マーレのいりえ [Noki Bay](districts/04_delfino_plaza.md#マーレのいりえ-noki-bay) | [Delfino Plaza](boards/04_delfino_plaza.md) |
| [Waluigi](characters/19_waluigi.md) | キャッチャー [Catcher](districts/00_mario_stadium.md#キャッチャー-catcher) | [Mario Stadium](boards/00_mario_stadium.md) |
| [Toad](characters/20_toad.md) | えっけんの間 [Audience Hall](districts/06_peach_s_castle.md#えっけんの間-audience-hall) | [Peach's Castle](boards/06_peach_s_castle.md) |
| [Birdo](characters/21_birdo.md) | ピンクヨッシー [Pink Yoshi](districts/01_yoshi_s_island.md#ピンクヨッシー-pink-yoshi) | [Yoshi's Island](boards/01_yoshi_s_island.md) |

Some are obvious: Peach has her own room and the Dragonlord his castle. Some are jokes. Waluigi gets Catcher and calls it a plain district, and Carver, a martial artist, gets the Fire Claw. Bianca's is the Circle of Fire, and she asks whether you will marry her now.

Ghost Ship and Super Mushroom have no home district.

The lines themselves are in the [district entries](districts/README.md).

## In the code

The table at `0x02222ED8` in overlay 0 holds a map id and a district number (two u32) for character ids 0–21. `Ai_CharaMapDistrictMatch` compares it with the square the character is about to buy. `Ai_DecideUnownedSquare` sets the flag at player control +0x904 on a match, and `AITalk_PickEndMsg` reads that flag when it picks the line. The flag changes only what the character says there; `Ai_DecideUnownedSquare` has already decided to buy by then.

## Sources

- The ROM, through the table and functions named above, and the `AITalk*.itms` messages.
