# Coins

[Wiki index](README.md)

Coins are spent in the costume shop (きせかえショップ; see [the park](park.md)).
After a game the result screen (overlay 2) adds four amounts and passes
their sum to `GameData_AddMoney` (`Result_UpdatePage7`; the amounts are kept
×16 at `0x021E8380` +0x104..+0x110 while they count up).

## Opponents finished above

`SceneResult_Init` lists the opponents who finish below the player
(`Result_GetPlayerRank`) and, for each, adds the entry of table `0x021E3CF8`
for that character's rank byte (the u16 copy at `0x021E3DB6`, equal to the
[AI rank byte](characters/README.md) for ids 0–21):

| Rank byte | Coins |
|---|---|
| 0 | 30 |
| 1 | 25 |
| 2 | 20 |
| 3 | 15 |
| 4 | 10 |

Characters with id 0x16 or more (the support characters and other
players' avatars) count as rank byte 2 (20 coins). A player who finishes above
nobody gets 5 coins instead.

## Reaching the target

When the player's assets reach the target, the first entry of table
`0x021E4020` (8-byte entries: limit, coins) whose limit is above the target
gives the bonus:

| Target | Coins |
|---|---|
| 0 – 49999 G | 0 |
| 50000 – 99999 G | 3 |
| 100000 – 149999 G | 6 |
| 150000 – 199999 G | 9 |
| 200000 – 249999 G | 12 |
| 250000 – 299999 G | 15 |
| 300000 – 349999 G | 18 |
| 350000 – 399999 G | 21 |
| 400000 – 449999 G | 24 |
| 450000 – 499999 G | 27 |
| 500000 – 549999 G | 30 |
| 550000 – 599999 G | 33 |
| 600000 – 649999 G | 36 |
| 650000 – 699999 G | 39 |
| 700000 – 749999 G | 42 |
| 750000 – 799999 G | 45 |
| 800000 – 849999 G | 48 |
| 850000 – 899999 G | 51 |
| 900000 – 949999 G | 54 |
| 950000 – 999998 G | 57 |
| 999999 – 999999 G | 60 |

## Awards

`Result_DetermineAwards` gives each award a tier (0–2) and adds coins from
table `0x021E3E34` (s16, three per award) when the player wins it. The three
main awards (+0x108) and 17 special awards (+0x10C) are described by
ThemeParkSysMsg 84–86 and 87–103:

| Award | Description (ThemeParkSysMsg) | Coins by tier 0 / 1 / 2 |
|---|---|---|
| main 0 | 買い物料をたくさんもらう。 (84) | 15 / 10 / 7 |
| main 1 | お店の値段の合計が多い。 (85) | 15 / 10 / 7 |
| main 2 | 株でたくさんもうける。 (86) | 15 / 10 / 7 |
| special 0 | お店をたくさんもつ。 (87) | 12 / 8 / 5 |
| special 1 | 株をたくさんもつ。 (88) | 12 / 8 / 5 |
| special 2 | 1度にもらった買い物料が多い。 (89) | 12 / 8 / 5 |
| special 3 | ほかの人の株資産をたくさん減らす。 (90) | 12 / 8 / 5 |
| special 4 | たくさん5倍買いをする。 (91) | 12 / 8 / 5 |
| special 5 | 自分のお店にたくさん止まってもらう。 (92) | 12 / 8 / 5 |
| special 6 | チャンスカードを8枚　連続でそろえる。 (93) | 12 / 8 / 5 |
| special 7 | ほかの人の増資でたくさんもうける。 (94) | 12 / 8 / 5 |
| special 8 | ほかの人を破産させて優勝する。 (95) | 12 / 8 / 5 |
| special 9 | すべてのお店を自分のものにして優勝する。 (96) | 20 / 8 / 5 |
| special 10 | 1軒もお店を買わずに優勝する。 (97) | 20 / 8 / 5 |
| special 11 | 1度も株をもたずに優勝する。 (98) | 20 / 8 / 5 |
| special 12 | ほかの人に払った買い物料が少ない。 (99) | 20 / 8 / 5 |
| special 13 | カジノのスロットで777をそろえる。 (100) | 12 / 8 / 5 |
| special 14 | 分け前をたくさんもらう。 (101) | 12 / 8 / 5 |
| special 15 | 配当をたくさんもらう。 (102) | 12 / 8 / 5 |
| special 16 | お金を1度にたくさんもうける。 (103) | 12 / 8 / 5 |

How the tier is chosen (thresholds at `0x021E3EF8`) is not yet worked out.

## Sources

- The ROM, through the functions and tables named above.
