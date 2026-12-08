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
| 1 | 方向転換できる！ *(Change course!)* (0) | `ChanceEvt_FreeDirection` |
| 2 | Bダッシュ！もう1回すすむ！ *(B Dash! Move again!)* (1) | `ChanceEvt_MoveAgain` |
| 3 | チャンス以外の好きなところにワープ！ *(Warp anywhere but a Venture square!)* (2) | `ChanceEvt_Warp` |
| 4 | だれかに100Ｇあげる！ *(Give someone 100G!)* (3) | `ChanceEvt_GiveMoneyToPlayer` |
| 5 | 好きなお店か空き地に行ける！ *(Go to any shop or vacant plot!)* (4) | `ChanceEvt_Warp` |
| 6 | 好きなチャンスに行ける！ *(Go to any Venture square!)* (5) | `ChanceEvt_Warp` |
| 7 | 大ラッキー！お店の値段が7％アップ！ *(Big luck! Shop values up 7%!)* (6) | `ChanceEvt_ChangeOwnShopPrices` |
| 8 | 国民の3割増しデー！もう1回すすむ！ *(National 30%-Up Day! Move again!)* (7) | `ChanceEvt_MoveAgain` |
| 9 | 全店にラリホー！もう1回すすむ！ *(Snooze on every shop! Move again!)* (8) | `ChanceEvt_MoveAgain` |
| 10 | 国民の半額デー！もう1回すすむ！ *(National Half-Price Day! Move again!)* (9) | `ChanceEvt_MoveAgain` |
| 11 | いただきチャンス！出た目の11倍みんなからもらう！ *(Cash-in chance! Your roll x 11G from everyone!)* (10) | `ChanceEvt_DiceIncome` |
| 12 | 増資チャンス！好きなお店に増資できます！ *(Invest chance! Invest in any shop you like!)* (11) | `ChanceEvt_Invest` |
| 13 | ちょーヒサン！お店の値段が13％ダウン！ *(Awful luck! Shop values down 13%!)* (12) | `ChanceEvt_ChangeOwnShopPrices` |
| 14 | ヒサン！みんなに30Ｇずつあげる！ *(Bad luck! Give everyone 30G each!)* (13) | `ChanceEvt_Pay30GPerPlayer` |
| 15 | いただきチャンス！出た目の50倍もらえる！ *(Cash-in chance! Get your roll x 50G!)* (14) | `ChanceEvt_DiceIncome` |
| 16 | 景気回復！3エリアの景気が回復します！ *(Recovery! 3 districts' prices recover!)* (15) | `ChanceEvt_AreaSlotRaise10` |
| 17 | ボーナス！賞金の半分がもらえます！ *(Bonus! Get half your salary!)* (16) | `ChanceEvt_Income` |
| 18 | ぎんこうに2倍の値段でお店を売る！ *(Sell a shop to the bank for twice its value!)* (17) | `ChanceEvt_SellShop` |
| 19 | 深夜料金！ *(Late-night rates!)* (18) | `ChanceEvt_OwnShopsOneTurnFee` |
| 20 | 好きなお店の値段が20％アップ！ *(Raise any shop's value by 20%!)* (19) | `ChanceEvt_RaiseShopPrice` |
| 21 | どこかの株を20枚もらえる！ *(Get 20 shares in a district!)* (20) | `ChanceEvt_GetAreaStock` |
| 22 | 2倍で払いもどしチャンス！ *(Refund at double value chance!)* (21) | `ChanceEvt_SellShop` |
| 23 | 巨大キノコ！好きなお店の値段が50％アップ！ *(Mega Mushroom! Raise a shop's value 50%!)* (22) | `ChanceEvt_RaiseShopPrice` |
| 24 | ぎんこうに値段＋200Ｇでお店を売る！ *(Sell a shop to the bank for value + 200G!)* (23) | `ChanceEvt_SellShop` |
| 25 | 半額サービスデー！ *(Half-Price Service Day!)* (24) | `ChanceEvt_OwnShopsOneTurnFee` |
| 26 | 超ラッキーチャンス！分け前がいっぱいもらえます！ *(Super lucky! Get lots of commission!)* (25) | `ChanceEvt_ShopFeeModifier` |
| 27 | 特別収入！もっているお店×27Ｇもらえる！ *(Special income! Get 27G per shop you own!)* (26) | `ChanceEvt_Income27GPerShop` |
| 28 | おどる宝石があらわれた！ *(A goodybag appeared!)* (27) | `ChanceEvt_PlaceExtraChara4` |
| 29 | ほかの人がいる好きなところへワープ！ *(Warp to where another player is!)* (28) | `ChanceEvt_PickOtherPlayerSquare` |
| 30 | 国民の100Ｇきんいつデー！もう1回すすむ！ *(National 100G Flat-Fee Day! Move again!)* (29) | `ChanceEvt_MoveAgain` |
| 31 | どこかのエリアのお店の値段が10％値上がり！ *(A district's shop values rise 10%!)* (30) | `ChanceEvt_AreaSlot` |
| 32 | どこかのエリアのお店の値段が20％値上がり！ *(A district's shop values rise 20%!)* (31) | `ChanceEvt_AreaSlot` |
| 33 | 3倍で払いもどしチャンス！ *(Refund at triple value chance!)* (32) | `ChanceEvt_SellShop` |
| 34 | あまいいき！いきなり休日！ *(Sweet Breath! Shops closed!)* (33) | `ChanceEvt_OwnShopsOneTurnFee` |
| 35 | 好きな株を35％高く売れる！ *(Sell any stock for 35% more!)* (34) | `ChanceEvt_SellStock` |
| 36 | 増資チャンス！100Ｇ払って増資できます！ *(Invest chance! Pay 100G to invest!)* (35) | `ChanceEvt_Invest` |
| 37 | どこかのエリアのお店の値段が30％値上がり！ *(A district's shop values rise 30%!)* (36) | `ChanceEvt_AreaSlot` |
| 38 | 好きな株を10％高く買える！ *(Buy any stock for 10% more!)* (37) | `ChanceEvt_BuyStock` |
| 39 | だれかに50Ｇあげる！ *(Give someone 50G!)* (38) | `ChanceEvt_GiveMoneyToPlayer` |
| 40 | 大こう水はっせい！ *(Huge flood!)* (39) | `ChanceEvt_AreaSlot` |
| 41 | どこかの株が10％値下がり！ *(A district's stock falls 10%!)* (40) | `ChanceEvt_AreaSlot2` |
| 42 | どこかの株が20％値下がり！ *(A district's stock falls 20%!)* (41) | `ChanceEvt_AreaSlot2` |
| 43 | 資産税！持ち株×2Ｇ払う！ *(Asset tax! Pay 2G per share!)* (42) | `ChanceEvt_PayPerShare` |
| 44 | イオナズンをとなえた！ *(You cast Kaboom!)* (43) | `ChanceEvt_AreaPriceChange` |
| 45 | じぎょう税！お店1軒につき20Ｇ払う！ *(Business tax! Pay 20G per shop!)* (44) | `ChanceEvt_Pay20GPerShop` |
| 46 | 臨時支出！スピードいはんで150Ｇの支払い！ *(Surprise cost! Speeding fine: pay 150G!)* (45) | `ChanceEvt_Pay150G` |
| 47 | パルプンテをとなえた！ *(You cast Hocus Pocus!)* (46) | `ChanceEvt_ChangeAllOwnedShops` |
| 48 | どこかのエリアのお店の値段が10％値下がり！ *(A district's shop values fall 10%!)* (47) | `ChanceEvt_AreaSlot` |
| 49 | どこかのエリアのお店の値段が20％値下がり！ *(A district's shop values fall 20%!)* (48) | `ChanceEvt_AreaSlot` |
| 50 | 今すすんだ数だけもう1回すすむ！ *(Move again as far as you just moved!)* (49) | `ChanceEvt_MoveExtraSteps` |
| 51 | あと1つすすむ！ *(Move 1 more!)* (50) | `ChanceEvt_MoveExtraSteps` |
| 52 | あと2つすすむ！ *(Move 2 more!)* (51) | `ChanceEvt_MoveExtraSteps` |
| 53 | ルーラでぎんこうへワープ！ *(Cast Zoom and warp to the bank!)* (52) | `ChanceEvt_PayToGoToBank` |
| 54 | 100Ｇ払ってぎんこうに行ける！ *(Pay 100G to go to the bank!)* (53) | `ChanceEvt_PayToGoToBank` |
| 55 | 無料招待サービスつきでもう1回すすむ！ *(Move again with free-visit service!)* (54) | `ChanceEvt_MoveAgain` |
| 56 | 半額割引サービスつきでもう1回すすむ！ *(Move again with half-price service!)* (55) | `ChanceEvt_MoveAgain` |
| 57 | 好きな場所へワープできる！ *(Warp anywhere you like!)* (56) | `ChanceEvt_Warp` |
| 58 | 現金100Ｇでチャンス以外へワープできる！ *(Pay 100G to warp anywhere but a Venture!)* (57) | `ChanceEvt_Warp` |
| 59 | 好きな株を10％やすく買える！ *(Buy any stock for 10% less!)* (58) | `ChanceEvt_BuyStock` |
| 60 | どこかの株が10％値上がり！ *(A district's stock rises 10%!)* (59) | `ChanceEvt_AreaSlot2` |
| 61 | 株に10％の配当がつきます！ *(Get a 10% stock dividend!)* (60) | `ChanceEvt_StockDividend` |
| 62 | 株に20％の配当がつきます！ *(Get a 20% stock dividend!)* (61) | `ChanceEvt_StockDividend` |
| 63 | どこかの株が20％値上がり！ *(A district's stock rises 20%!)* (62) | `ChanceEvt_AreaSlot2` |
| 64 | どこかの株が30％値上がり！ *(A district's stock rises 30%!)* (63) | `ChanceEvt_AreaSlot2` |
| 65 | 5倍買いチャンス！ *(5x buyout chance!)* (64) | `ChanceEvt_BuyVacantShop` |
| 66 | いちばん高い株を10枚もらえる！ *(Get 10 shares of the priciest stock!)* (65) | `ChanceEvt_Get10AreaStock` |
| 67 | 好きな株が買える！ *(Buy any stock you like!)* (66) | `ChanceEvt_BuyStock` |
| 68 | スーパーハイテンション！ *(Super High Tension!)* (67) | `ChanceEvt_OwnShopsOneTurnFee` |
| 69 | 好きな株を20％高く売れる！ *(Sell any stock for 20% more!)* (68) | `ChanceEvt_SellStock` |
| 70 | いきなりレベルアップ！賞金がもらえる！ *(Sudden promotion! Get a salary!)* (69) | `ChanceEvt_PrizeMoney` |
| 71 | 臨時収入！ *(Windfall!)* (70) | `ChanceEvt_Income` |
| 72 | 援助金！お店1軒につき20Ｇもらえる！ *(Subsidy! Get 20G per shop!)* (71) | `ChanceEvt_Income20GPerShop` |
| 73 | お店買い取りチャンス！ *(Shop buyout chance!)* (72) | `ChanceEvt_BuyVacantShop` |
| 74 | 自分のお店を1つ2倍の値段で競売に出す！ *(Auction a shop of yours at twice its value!)* (73) | `ChanceEvt_SellShop` |
| 75 | 2倍の値段でお店買い取りチャンス！ *(Buy a shop for twice its value!)* (74) | `ChanceEvt_BuyVacantShop` |
| 76 | お宝をはっけん！500Ｇで売れました！ *(Got treasure! It sold for 500G!)* (75) | `ChanceEvt_Income500Or50` |
| 77 | すべてのエリアの株を5枚ずつもらえる！ *(Get 5 shares in every district!)* (76) | `ChanceEvt_Get5StockEveryArea` |
| 78 | ＋200Ｇでお店　買い取りチャンス！ *(Buy a shop for its value + 200G!)* (77) | `ChanceEvt_BuyVacantShop` |
| 79 | 3倍買いチャンス！ *(3x buyout chance!)* (78) | `ChanceEvt_BuyVacantShop` |
| 80 | 建設ラッシュ！ *(Building boom!)* (79) | `ChanceEvt_ChangeAllOwnedShops2` |
| 81 | メダパニをとなえた！ *(You cast Fuddle!)* (80) | `ChanceEvt_OthersMoveOnly1` |
| 82 | ラックのたねがまわりの　お店に幸せをはこんだ！ *(A seed of luck brought joy to shops nearby!)* (81) | `ChanceEvt_AreaPriceChange` |
| 83 | バシルーラをとなえた！ *(You cast Bazoom!)* (82) | `ChanceEvt_MovePlayers` |
| 84 | メラゾーマをとなえた！ *(You cast Kafrizzle!)* (83) | `ChanceEvt_ShopPriceDown50` |
| 85 | いただきチャンス！出た目の100倍もらえる！ *(Cash-in chance! Get your roll x 100G!)* (84) | `ChanceEvt_DiceIncome` |
| 86 | むりやりプレゼント！みんなから100Ｇ　もらう！ *(Forced gift! Take 100G from everyone!)* (85) | `ChanceEvt_Pay100GPerPlayer` |
| 87 | ぎんこうからのプレゼント！50Ｇもらう！ *(A gift from the bank! Get 50G!)* (86) | `ChanceEvt_Income500Or50` |
| 88 | ならびかえ！ *(Shuffle!)* (87) | `ChanceEvt_SwapPositions` |
| 89 | どこでもカードタイフーン！ *(Anywhere Card typhoon!)* (88) | `ChanceEvt_AllGetDokodemoCard` |
| 90 | すべて深夜料金！ *(Late-night rates at every shop!)* (89) | `ChanceEvt_AllShopFees30` |
| 91 | ホイミスライムがあらわれた！ *(A Healslime appeared!)* (90) | `ChanceEvt_PlaceExtraChara5` |
| 92 | ジュゲム登場！ *(Lakitu appears!)* (91) | `ChanceEvt_PlaceExtraChara6` |
| 93 | ハッスルダンス！なんと　お店が元気になった！ *(Hustle Dance! The shops perk up!)* (92) | `ChanceEvt_ChangeOwnShopPrices` |
| 94 | 建築王！ *(Master Builder!)* (93) | `ChanceEvt_Get10PctOfShopValue` |
| 95 | パーティーするから全員集合！ *(Party time! Everyone gather!)* (94) | `ChanceEvt_MovePlayers` |
| 96 | 自分以外のだれかのところへきんきゅう集合！ *(All rush to someone else's square!)* (95) | `ChanceEvt_MovePlayers` |
| 97 | 好きなエリアの株価を20％上げる！ *(Raise any district's stock by 20%!)* (96) | `ChanceEvt_AreaSlot2` |
| 98 | 4倍買いチャンス！ *(4x buyout chance!)* (97) | `ChanceEvt_BuyVacantShop` |
| 99 | ラッキープレゼント！中身はな～に？ *(Lucky present! What's inside?)* (98) | `ChanceEvt_Present` |
| 100 | どこでもカードを1枚もらえる！ *(Get 1 Anywhere Card!)* (99) | `Player_GiveDokodemoCard` |

## Entries after 100

Entries 101–111 of the handler table are the casino results that play as
cards: `BoardCasino_StartResultCard` maps the result number a minigame left
at `0x02228CD8` +0x218 to cards 0x65–0x6F (see
[minigames](minigames/README.md#results-that-play-as-cards)). They have no
CardMsg text and no `chancecard.bin` record. Entry 0 is `ChanceEvt_None`.
