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
| 0 | [Dragonlord](00_dragonlord.md) | りゅうおう | りゅうおう | Dragon Quest | 0 | 300 |
| 1 | [Pudding](01_pudding.md) | プリン | プリン | Dragon Quest | 3 | 284 |
| 2 | [Alena](02_alena.md) | アリーナ | アリーナ | Dragon Quest | 2 | 329 |
| 3 | [Kiryl](03_kiryl.md) | クリフト | クリフト | Dragon Quest | 3 | 304 |
| 4 | [Bianca](04_bianca.md) | ビアンカ | ビアンカ | Dragon Quest | 2 | 288 |
| 5 | [Yangus](05_yangus.md) | ヤンガス | ヤンガス | Dragon Quest | 4 | 304 |
| 6 | [Jessica](06_jessica.md) | ゼシカ | ゼシカ | Dragon Quest | 0 | 300 |
| 7 | [Angelo](07_angelo.md) | ククール | ククール | Dragon Quest | 1 | 432 |
| 8 | [Hassan](08_hassan.md) | ハッサン | ハッサン | Dragon Quest | 3 | 291 |
| 9 | [Platypunk](09_platypunk.md) | ももんじゃ | ももんじゃ | Dragon Quest | 3 | 312 |
| 10 | [Slime](10_slime.md) | スライム | スライム | Dragon Quest | 4 | 300 |
| 11 | [Mario](11_mario.md) | マリオ | マリオ | Super Mario | 1 | 327 |
| 12 | [Luigi](12_luigi.md) | ルイージ | ルイージ | Super Mario | 3 | 300 |
| 13 | [Peach](13_peach.md) | ピーチ | ピーチ | Super Mario | 0 | 313 |
| 14 | [Daisy](14_daisy.md) | デイジー | デイジー | Super Mario | 3 | 337 |
| 15 | [Yoshi](15_yoshi.md) | ヨッシー | ヨッシー | Super Mario | 2 | 293 |
| 16 | [Bowser](16_bowser.md) | クッパ | クッパ | Super Mario | 1 | 451 |
| 17 | [Wario](17_wario.md) | ワリオ | ワリオ | Super Mario | 2 | 291 |
| 18 | [Donkey Kong](18_donkey_kong.md) | DK | ドンキーコング | Super Mario | 4 | 264 |
| 19 | [Waluigi](19_waluigi.md) | ワルイージ | ワルイージ | Super Mario | 3 | 276 |
| 20 | [Toad](20_toad.md) | キノピオ | キノピオ | Super Mario | 3 | 313 |
| 21 | [Birdo](21_birdo.md) | キャサリン | キャサリン | Super Mario | 4 | 317 |
| 22 | [ジュエル](22_juel.md) | ジュエル | ジュエル | support | 5 | 31 |
| 23 | [ホイミン](23_hoimin.md) | ホイミン | ホイミン | support | 5 | 19 |
| 24 | [Lakitu](24_lakitu.md) | ジュゲム | ジュゲム | support | 5 | 17 |

"Talk messages" counts the non-empty entries of the character's
`/msg/chara/*.itms` file (see [formats/talk.md](../../docs/formats/talk.md) and
[formats/ena.md](../../docs/formats/ena.md)).

Tour mode opens 14 of the 22 opponents for Free Play (see
[Tour mode § Rewards and unlocks](../tours/README.md#rewards-and-unlocks)). No
stage opens the other eight, four from each series: プリン, クリフト, ヤンガス,
スライム, マリオ, ピーチ, ヨッシー and キノピオ.

## Sources

- The ROM, at the addresses given.
