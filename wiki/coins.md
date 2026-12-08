# Coins

[Wiki index](README.md)

Coins are spent in the costume shop (きせかえショップ *(Dress-Up Shop)*; see [the park](park.md)).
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

| Award | Description (ThemeParkSysMsg) | Thresholds for tier 0 / 1 / 2 | Coins by tier 0 / 1 / 2 |
|---|---|---|---|
| main 0 | 買い物料をたくさんもらう。 *(Collect lots of shop fees.)* (84) | ≥ 10000 / ≥ 6000 / ≥ 3000 | 15 / 10 / 7 |
| main 1 | お店の値段の合計が多い。 *(Have shops worth a lot in total.)* (85) | ≥ 10000 / ≥ 7000 / ≥ 4000 | 15 / 10 / 7 |
| main 2 | 株でたくさんもうける。 *(Make a lot from stocks.)* (86) | ≥ 10000 / ≥ 7000 / ≥ 4000 | 15 / 10 / 7 |
| special 0 | お店をたくさんもつ。 *(Own lots of shops.)* (87) | ≥ 18 / ≥ 15 / ≥ 12 | 12 / 8 / 5 |
| special 1 | 株をたくさんもつ。 *(Own lots of stock.)* (88) | ≥ 800 / ≥ 500 / ≥ 300 | 12 / 8 / 5 |
| special 2 | 1度にもらった買い物料が多い。 *(Collect big shop fees at one time.)* (89) | ≥ 9000 / ≥ 6000 / ≥ 3000 | 12 / 8 / 5 |
| special 3 | ほかの人の株資産をたくさん減らす。 *(Cut others' stock value by a lot.)* (90) | ≥ 9000 / ≥ 6000 / ≥ 3000 | 12 / 8 / 5 |
| special 4 | たくさん5倍買いをする。 *(Buy out lots of shops.)* (91) | ≥ 5 / ≥ 4 / ≥ 3 | 12 / 8 / 5 |
| special 5 | 自分のお店にたくさん止まってもらう。 *(Have others stop at your shops a lot.)* (92) | ≥ 60 / ≥ 40 / ≥ 20 | 12 / 8 / 5 |
| special 6 | チャンスカードを8枚　連続でそろえる。 *(Line up 8 venture cards in a row.)* (93) | ≥ 3 / ≥ 2 / ≥ 1 | 12 / 8 / 5 |
| special 7 | ほかの人の増資でたくさんもうける。 *(Earn a lot from others' investments.)* (94) | ≥ 9000 / ≥ 6000 / ≥ 3000 | 12 / 8 / 5 |
| special 8 | ほかの人を破産させて優勝する。 *(Win by bankrupting someone.)* (95) | ≥ 3 / ≥ 2 / ≥ 1 | 12 / 8 / 5 |
| special 9 | すべてのお店を自分のものにして優勝する。 *(Win by owning every shop.)* (96) | — (tier 0 only) | 20 / 8 / 5 |
| special 10 | 1軒もお店を買わずに優勝する。 *(Win without buying a single shop.)* (97) | ≥ 6000 / ≥ 4000 / ≥ 2000 | 20 / 8 / 5 |
| special 11 | 1度も株をもたずに優勝する。 *(Win without ever owning stock.)* (98) | ≥ 6000 / ≥ 4000 / ≥ 2000 | 20 / 8 / 5 |
| special 12 | ほかの人に払った買い物料が少ない。 *(Pay little in shop fees to others.)* (99) | ≤ 200 / ≤ 400 / ≤ 600 | 20 / 8 / 5 |
| special 13 | カジノのスロットで777をそろえる。 *(Hit 777 on the arcade slots.)* (100) | ≥ 1 (tier 0 only) | 12 / 8 / 5 |
| special 14 | 分け前をたくさんもらう。 *(Collect lots of commission.)* (101) | ≥ 800 / ≥ 500 / ≥ 300 | 12 / 8 / 5 |
| special 15 | 配当をたくさんもらう。 *(Collect lots of dividends.)* (102) | ≥ 4000 / ≥ 3000 / ≥ 2000 | 12 / 8 / 5 |
| special 16 | お金を1度にたくさんもうける。 *(Earn lots of gold at one time.)* (103) | ≥ 12000 / ≥ 10000 / ≥ 8000 | 12 / 8 / 5 |

The thresholds are s16 triples at `0x021E3EF8` +0x2C..+0xA2, one per award.
Each player's value for the award is checked against them in order, and the
first one it reaches gives the tier; a value that reaches none gives no tier.
Special award 12 counts down (at or below), special award 13 has one
threshold, and special award 9 has none and is given only at tier 0. Some
special awards also test player flags first (+0x1CC, +0x218).

## Award names

The result screen names each award from the word table at `0x021E5504`
and labels the number it compares from the table at `0x021E54B4`
(`Result_UpdatePage6`), one entry per award in the order above:

| Award | Name | What is compared |
|---|---|---|
| main 0 | いただき王 *(Collector)* | いただき総額 *(Total fees)* |
| main 1 | 不動産王 *(Landlord)* | お店資産 *(Shop value)* |
| main 2 | 証券王 *(Investor)* | 株もうけ額 *(Stock gains)* |
| special 0 | お店持ち賞 *(Shop Owner)* | お店の数 *(Shops owned)* |
| special 1 | 株持ち賞 *(Stockholder)* | 株数 *(Shares owned)* |
| special 2 | 最大いただき賞 *(Biggest Fee)* | 最大いただき額 *(Biggest fee)* |
| special 3 | 株下げ名人賞 *(Stock Cutter)* | 株下げ額 *(Stock value cut)* |
| special 4 | ５倍買い賞 *(Buyout Award)* | ５倍買い回数 *(Buyouts)* |
| special 5 | いただき回数賞 *(Fee Count)* | いただき回数 *(Fees collected)* |
| special 6 | ビンゴ賞 *(Bingo Award)* | そろえた列 *(Rows lined up)* |
| special 7 | あいのり賞 *(Ride-Along)* | もうけ額 *(Earnings)* |
| special 8 | 破産させ賞 *(Bankrupter)* | 破産させた人数 *(Bankrupted)* |
| special 9 | 世界制覇賞 *(Conqueror)* | お店の数 *(Shops owned)* |
| special 10 | 株の花道賞 *(Stocks Only)* | 株もうけ額 *(Stock gains)* |
| special 11 | お店道一直線賞 *(Shops Only)* | お店資産 *(Shop value)* |
| special 12 | 節約賞 *(Thrift Award)* | 支払い額 *(Fees paid)* |
| special 13 | ７７７賞 *(777 Award)* | ７７７を出した回数 *(Times hit 777)* |
| special 14 | 分け前マスター賞 *(Commissioner)* | 分け前額 *(Commission)* |
| special 15 | 配当マスター賞 *(Dividend Pro)* | 配当額 *(Dividends)* |
| special 16 | 一発千金賞 *(Jackpot)* | もうけ額 *(Earnings)* |

The list of the three main awards' winners (`Result_ShowAwardWinnersSub`) shows
該当者なし *(No winner)* (`0x021E56A8`) for an award no player won.

## Sources

- The ROM, through the functions and tables named above.
