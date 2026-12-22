# Characters

[Wiki index](../README.md)

The character table at `0x020B47E4` (ARM9, read by `Chara_GetInfo`) has 25
entries of 0x20 bytes: +0 the id, +4 the name (5 UTF-16 units), +0xE the
kana reading (8 units). Ids 0–10 are Dragon Quest characters, 11–21 Super
Mario characters, and 22–24 the support characters, whose talk files are
named `OjamaTalk*`. Ids 0x19 and up are the players' avatars
(`0x021BA810`, 0x34 bytes each).

The AI rank byte is the per-character byte at `0x022232B4` in overlay 0,
which `PlayerCtl_Init` stores at +0x1C: 0–4 for ids 0–21 and 5 for the
support characters. 0 is the strongest: the result screen pays the most coins
for finishing above a rank-0 opponent ([coins](../coins.md)).

| Id | Character | Name in the ROM | Reading | Series | AI rank | Talk messages |
|---|---|---|---|---|---|---|
| 0 | [Dragonlord](00_dragonlord.md) | りゅうおう *(Dragonlord)* | りゅうおう *(Dragonlord)* | Dragon Quest | 0 | 300 |
| 1 | [Princessa](01_pudding.md) | プリン *(Princessa)* | プリン *(Princessa)* | Dragon Quest | 3 | 284 |
| 2 | [Alena](02_alena.md) | アリーナ *(Alena)* | アリーナ *(Alena)* | Dragon Quest | 2 | 329 |
| 3 | [Kiryl](03_kiryl.md) | クリフト *(Kiryl)* | クリフト *(Kiryl)* | Dragon Quest | 3 | 304 |
| 4 | [Bianca](04_bianca.md) | ビアンカ *(Bianca)* | ビアンカ *(Bianca)* | Dragon Quest | 2 | 288 |
| 5 | [Yangus](05_yangus.md) | ヤンガス *(Yangus)* | ヤンガス *(Yangus)* | Dragon Quest | 4 | 304 |
| 6 | [Jessica](06_jessica.md) | ゼシカ *(Jessica)* | ゼシカ *(Jessica)* | Dragon Quest | 0 | 300 |
| 7 | [Angelo](07_angelo.md) | ククール *(Angelo)* | ククール *(Angelo)* | Dragon Quest | 1 | 432 |
| 8 | [Carver](08_hassan.md) | ハッサン *(Carver)* | ハッサン *(Carver)* | Dragon Quest | 3 | 291 |
| 9 | [Platypunk](09_platypunk.md) | ももんじゃ *(Platypunk)* | ももんじゃ *(Platypunk)* | Dragon Quest | 3 | 312 |
| 10 | [Slime](10_slime.md) | スライム *(Slime)* | スライム *(Slime)* | Dragon Quest | 4 | 300 |
| 11 | [Mario](11_mario.md) | マリオ *(Mario)* | マリオ *(Mario)* | Super Mario | 1 | 327 |
| 12 | [Luigi](12_luigi.md) | ルイージ *(Luigi)* | ルイージ *(Luigi)* | Super Mario | 3 | 300 |
| 13 | [Peach](13_peach.md) | ピーチ *(Peach)* | ピーチ *(Peach)* | Super Mario | 0 | 313 |
| 14 | [Daisy](14_daisy.md) | デイジー *(Daisy)* | デイジー *(Daisy)* | Super Mario | 3 | 337 |
| 15 | [Yoshi](15_yoshi.md) | ヨッシー *(Yoshi)* | ヨッシー *(Yoshi)* | Super Mario | 2 | 293 |
| 16 | [Bowser](16_bowser.md) | クッパ *(Bowser)* | クッパ *(Bowser)* | Super Mario | 1 | 451 |
| 17 | [Wario](17_wario.md) | ワリオ *(Wario)* | ワリオ *(Wario)* | Super Mario | 2 | 291 |
| 18 | [Donkey Kong](18_donkey_kong.md) | DK | ドンキーコング *(Donkey Kong)* | Super Mario | 4 | 264 |
| 19 | [Waluigi](19_waluigi.md) | ワルイージ *(Waluigi)* | ワルイージ *(Waluigi)* | Super Mario | 3 | 276 |
| 20 | [Toad](20_toad.md) | キノピオ *(Toad)* | キノピオ *(Toad)* | Super Mario | 3 | 313 |
| 21 | [Birdo](21_birdo.md) | キャサリン *(Birdo)* | キャサリン *(Birdo)* | Super Mario | 4 | 317 |
| 22 | [ジュエル *(Gumdrops)*](22_juel.md) | ジュエル *(Gumdrops)* | ジュエル *(Gumdrops)* | support | 5 | 31 |
| 23 | [ホイミン *(Healie)*](23_hoimin.md) | ホイミン *(Healie)* | ホイミン *(Healie)* | support | 5 | 19 |
| 24 | [Lakitu](24_lakitu.md) | ジュゲム *(Lakitu)* | ジュゲム *(Lakitu)* | support | 5 | 17 |

"Talk messages" counts the non-empty entries of the character's
`/msg/chara/*.itms` file (see [formats/talk.md](../../docs/formats/talk.md) and
[formats/ena.md](../../docs/formats/ena.md)).

Tour mode opens 14 of the 22 opponents for Free Play (see
[Tour mode § Rewards and unlocks](../tours/README.md#rewards-and-unlocks)). No
stage opens the other eight, four from each series: プリン *(Princessa)*, クリフト *(Kiryl)*, ヤンガス *(Yangus)*,
スライム *(Slime)*, マリオ *(Mario)*, ピーチ *(Peach)*, ヨッシー *(Yoshi)* and キノピオ *(Toad)*.

## Sources

- The ROM, at the addresses given.
