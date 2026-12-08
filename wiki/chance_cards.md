# Chance cards

[Wiki index](README.md)

There are 100 chance cards, numbered 1–100. For card *n* the game uses:

- **Text**: CardMsg *n* − 1 (`Chance_LoadCardImage` loads it with `Msg_InitAndLoadString`).
- **Picture**: record *n* − 1 of `sys/chancecard.bin` (`Chance_LoadCardImage` seeks to
  (*n* − 1) × 0xEB8; layout in [docs/formats/bin.md](../docs/formats/bin.md)). `make assets`
  draws them to `build/assets/verified/chancecard/card_NNN.png`, where NNN = *n* − 1.
- **Effect**: entry *n* of the handler table at `0x0222402C` (overlay 0), 8-byte
  pointer-to-member entries that `Chance_RunCardHandler` calls. Several cards share a
  handler, which then branches on the card number (overlay 0 symbols in
  `config/symbols.txt` list the cards and chanceEventMsg ids of each).

The texts are quoted as the ROM has them, with line breaks removed.

| Card | Text (CardMsg) | Handler |
|---|---|---|
| 1 | 方向転換できる！ (0) | `ChanceEvt_FreeDirection` |
| 2 | Bダッシュ！もう1回すすむ！ (1) | `ChanceEvt_MoveAgain` |
| 3 | チャンス以外の好きなところにワープ！ (2) | `ChanceEvt_Warp` |
| 4 | だれかに100Ｇあげる！ (3) | `ChanceEvt_GiveMoneyToPlayer` |
| 5 | 好きなお店か空き地に行ける！ (4) | `ChanceEvt_Warp` |
| 6 | 好きなチャンスに行ける！ (5) | `ChanceEvt_Warp` |
| 7 | 大ラッキー！お店の値段が7％アップ！ (6) | `ChanceEvt_ChangeOwnShopPrices` |
| 8 | 国民の3割増しデー！もう1回すすむ！ (7) | `ChanceEvt_MoveAgain` |
| 9 | 全店にラリホー！もう1回すすむ！ (8) | `ChanceEvt_MoveAgain` |
| 10 | 国民の半額デー！もう1回すすむ！ (9) | `ChanceEvt_MoveAgain` |
| 11 | いただきチャンス！出た目の11倍みんなからもらう！ (10) | `ChanceEvt_DiceIncome` |
| 12 | 増資チャンス！好きなお店に増資できます！ (11) | `ChanceEvt_Invest` |
| 13 | ちょーヒサン！お店の値段が13％ダウン！ (12) | `ChanceEvt_ChangeOwnShopPrices` |
| 14 | ヒサン！みんなに30Ｇずつあげる！ (13) | `ChanceEvt_Pay30GPerPlayer` |
| 15 | いただきチャンス！出た目の50倍もらえる！ (14) | `ChanceEvt_DiceIncome` |
| 16 | 景気回復！3エリアの景気が回復します！ (15) | `ChanceEvt_AreaSlotRaise10` |
| 17 | ボーナス！賞金の半分がもらえます！ (16) | `ChanceEvt_Income` |
| 18 | ぎんこうに2倍の値段でお店を売る！ (17) | `ChanceEvt_SellShop` |
| 19 | 深夜料金！ (18) | `ChanceEvt_OwnShopsOneTurnFee` |
| 20 | 好きなお店の値段が20％アップ！ (19) | `ChanceEvt_RaiseShopPrice` |
| 21 | どこかの株を20枚もらえる！ (20) | `ChanceEvt_GetAreaStock` |
| 22 | 2倍で払いもどしチャンス！ (21) | `ChanceEvt_SellShop` |
| 23 | 巨大キノコ！好きなお店の値段が50％アップ！ (22) | `ChanceEvt_RaiseShopPrice` |
| 24 | ぎんこうに値段＋200Ｇでお店を売る！ (23) | `ChanceEvt_SellShop` |
| 25 | 半額サービスデー！ (24) | `ChanceEvt_OwnShopsOneTurnFee` |
| 26 | 超ラッキーチャンス！分け前がいっぱいもらえます！ (25) | `ChanceEvt_ShopFeeModifier` |
| 27 | 特別収入！もっているお店×27Ｇもらえる！ (26) | `ChanceEvt_Income27GPerShop` |
| 28 | おどる宝石があらわれた！ (27) | `ChanceEvt_PlaceExtraChara4` |
| 29 | ほかの人がいる好きなところへワープ！ (28) | `ChanceEvt_PickOtherPlayerSquare` |
| 30 | 国民の100Ｇきんいつデー！もう1回すすむ！ (29) | `ChanceEvt_MoveAgain` |
| 31 | どこかのエリアのお店の値段が10％値上がり！ (30) | `ChanceEvt_AreaSlot` |
| 32 | どこかのエリアのお店の値段が20％値上がり！ (31) | `ChanceEvt_AreaSlot` |
| 33 | 3倍で払いもどしチャンス！ (32) | `ChanceEvt_SellShop` |
| 34 | あまいいき！いきなり休日！ (33) | `ChanceEvt_OwnShopsOneTurnFee` |
| 35 | 好きな株を35％高く売れる！ (34) | `ChanceEvt_SellStock` |
| 36 | 増資チャンス！100Ｇ払って増資できます！ (35) | `ChanceEvt_Invest` |
| 37 | どこかのエリアのお店の値段が30％値上がり！ (36) | `ChanceEvt_AreaSlot` |
| 38 | 好きな株を10％高く買える！ (37) | `ChanceEvt_BuyStock` |
| 39 | だれかに50Ｇあげる！ (38) | `ChanceEvt_GiveMoneyToPlayer` |
| 40 | 大こう水はっせい！ (39) | `ChanceEvt_AreaSlot` |
| 41 | どこかの株が10％値下がり！ (40) | `ChanceEvt_AreaSlot2` |
| 42 | どこかの株が20％値下がり！ (41) | `ChanceEvt_AreaSlot2` |
| 43 | 資産税！持ち株×2Ｇ払う！ (42) | `ChanceEvt_PayPerShare` |
| 44 | イオナズンをとなえた！ (43) | `ChanceEvt_AreaPriceChange` |
| 45 | じぎょう税！お店1軒につき20Ｇ払う！ (44) | `ChanceEvt_Pay20GPerShop` |
| 46 | 臨時支出！スピードいはんで150Ｇの支払い！ (45) | `ChanceEvt_Pay150G` |
| 47 | パルプンテをとなえた！ (46) | `ChanceEvt_ChangeAllOwnedShops` |
| 48 | どこかのエリアのお店の値段が10％値下がり！ (47) | `ChanceEvt_AreaSlot` |
| 49 | どこかのエリアのお店の値段が20％値下がり！ (48) | `ChanceEvt_AreaSlot` |
| 50 | 今すすんだ数だけもう1回すすむ！ (49) | `ChanceEvt_MoveExtraSteps` |
| 51 | あと1つすすむ！ (50) | `ChanceEvt_MoveExtraSteps` |
| 52 | あと2つすすむ！ (51) | `ChanceEvt_MoveExtraSteps` |
| 53 | ルーラでぎんこうへワープ！ (52) | `ChanceEvt_PayToGoToBank` |
| 54 | 100Ｇ払ってぎんこうに行ける！ (53) | `ChanceEvt_PayToGoToBank` |
| 55 | 無料招待サービスつきでもう1回すすむ！ (54) | `ChanceEvt_MoveAgain` |
| 56 | 半額割引サービスつきでもう1回すすむ！ (55) | `ChanceEvt_MoveAgain` |
| 57 | 好きな場所へワープできる！ (56) | `ChanceEvt_Warp` |
| 58 | 現金100Ｇでチャンス以外へワープできる！ (57) | `ChanceEvt_Warp` |
| 59 | 好きな株を10％やすく買える！ (58) | `ChanceEvt_BuyStock` |
| 60 | どこかの株が10％値上がり！ (59) | `ChanceEvt_AreaSlot2` |
| 61 | 株に10％の配当がつきます！ (60) | `ChanceEvt_StockDividend` |
| 62 | 株に20％の配当がつきます！ (61) | `ChanceEvt_StockDividend` |
| 63 | どこかの株が20％値上がり！ (62) | `ChanceEvt_AreaSlot2` |
| 64 | どこかの株が30％値上がり！ (63) | `ChanceEvt_AreaSlot2` |
| 65 | 5倍買いチャンス！ (64) | `ChanceEvt_BuyVacantShop` |
| 66 | いちばん高い株を10枚もらえる！ (65) | `ChanceEvt_Get10AreaStock` |
| 67 | 好きな株が買える！ (66) | `ChanceEvt_BuyStock` |
| 68 | スーパーハイテンション！ (67) | `ChanceEvt_OwnShopsOneTurnFee` |
| 69 | 好きな株を20％高く売れる！ (68) | `ChanceEvt_SellStock` |
| 70 | いきなりレベルアップ！賞金がもらえる！ (69) | `ChanceEvt_PrizeMoney` |
| 71 | 臨時収入！ (70) | `ChanceEvt_Income` |
| 72 | 援助金！お店1軒につき20Ｇもらえる！ (71) | `ChanceEvt_Income20GPerShop` |
| 73 | お店買い取りチャンス！ (72) | `ChanceEvt_BuyVacantShop` |
| 74 | 自分のお店を1つ2倍の値段で販売に出す！ (73) | `ChanceEvt_SellShop` |
| 75 | 2倍の値段でお店買い取りチャンス！ (74) | `ChanceEvt_BuyVacantShop` |
| 76 | お宝をはっけん！500Ｇで売れました！ (75) | `ChanceEvt_Income500Or50` |
| 77 | すべてのエリアの株を5枚ずつもらえる！ (76) | `ChanceEvt_Get5StockEveryArea` |
| 78 | ＋200Ｇでお店　買い取りチャンス！ (77) | `ChanceEvt_BuyVacantShop` |
| 79 | 3倍買いチャンス！ (78) | `ChanceEvt_BuyVacantShop` |
| 80 | 建設ラッシュ！ (79) | `ChanceEvt_ChangeAllOwnedShops2` |
| 81 | メダパニをとなえた！ (80) | `ChanceEvt_OthersMoveOnly1` |
| 82 | ラックのたねがまわりの　お店に幸せをはこんだ！ (81) | `ChanceEvt_AreaPriceChange` |
| 83 | バシルーラをとなえた！ (82) | `ChanceEvt_MovePlayers` |
| 84 | メラゾーマをとなえた！ (83) | `ChanceEvt_ShopPriceDown50` |
| 85 | いただきチャンス！出た目の100倍もらえる！ (84) | `ChanceEvt_DiceIncome` |
| 86 | むりやりプレゼント！みんなから100Ｇ　もらう！ (85) | `ChanceEvt_Pay100GPerPlayer` |
| 87 | ぎんこうからのプレゼント！50Ｇもらう！ (86) | `ChanceEvt_Income500Or50` |
| 88 | ならびかえ！ (87) | `ChanceEvt_SwapPositions` |
| 89 | どこでもカードタイフーン！ (88) | `ChanceEvt_AllGetDokodemoCard` |
| 90 | すべて深夜料金！ (89) | `ChanceEvt_AllShopFees30` |
| 91 | ホイミスライムがあらわれた！ (90) | `ChanceEvt_PlaceExtraChara5` |
| 92 | ジュゲム登場！ (91) | `ChanceEvt_PlaceExtraChara6` |
| 93 | ハッスルダンス！なんと　お店が元気になった！ (92) | `ChanceEvt_ChangeOwnShopPrices` |
| 94 | 建築王！ (93) | `ChanceEvt_Get10PctOfShopValue` |
| 95 | パーティーするから全員集合！ (94) | `ChanceEvt_MovePlayers` |
| 96 | 自分以外のだれかのところへきんきゅう集合！ (95) | `ChanceEvt_MovePlayers` |
| 97 | 好きなエリアの株価を20％上げる！ (96) | `ChanceEvt_AreaSlot2` |
| 98 | 4倍買いチャンス！ (97) | `ChanceEvt_BuyVacantShop` |
| 99 | ラッキープレゼント！中身はな～に？ (98) | `ChanceEvt_Present` |
| 100 | どこでもカードを1枚もらえる！ (99) | `Player_GiveDokodemoCard` |

## Entries after 100

The table goes on past card 100. Entries 101–103 reuse chance handlers
(`ChanceEvt_Warp`, `ChanceEvt_RaiseShopPrice`, `ChanceEvt_OwnShopsOneTurnFee`)
and 104–111 are casino-event handlers (`CasinoEvt_OneTurnEffect`,
`CasinoEvt_Cards6A6B6D`, `CasinoEvt_PaperShopsToStraw`, `CasinoEvt_MovePlayersAway`).
None of them has a CardMsg text or a `chancecard.bin` record. Entry 0 is
`ChanceEvt_None`.
