# モンスターコロシアム

[Wiki index](../README.md) · [All minigames](README.md)

Overlay 23, files under `/casino/casino3/` (with some from casino1), casinoMsg 65–114.

Four monsters fight; each player bets on one that nobody else has taken
(`ColosseumBattle_BetOnCursor`).

## Monsters

`ColosseumBattle_Create` picks one of three sets of four from the table at
`0x02255E40` (records of 0x64 bytes; +4 name, +0x14 hit points, which damage
subtracts from, +0x60 odds × 10, shown as `n.n` by `ColosseumMonster_SetNameAndOdds`).

| Set | Name | Hit points | Odds |
|---|---|---|---|
| 1 | キャタピラー *(Killerpillar)* | 50 | 4.5 |
| 1 | ギズモ *(Cumaulus)* | 39 | 7.4 |
| 1 | おばけきのこ *(Funghoul)* | 39 | 8.1 |
| 1 | さまようよろい *(Restless armour)* | 52 | 4.0 |
| 2 | ゴーレム *(Golem)* | 90 | 1.5 |
| 2 | はぐれメタル *(Liquid metal slime)* | 3 | 10.0 |
| 2 | キメラ *(Chimaera)* | 47 | 5.0 |
| 2 | しりょうのきし *(Skeleton soldier)* | 51 | 4.0 |
| 3 | やまたのおろち *(Orochi)* | 96 | 5.5 |
| 3 | サラマンダー *(Infernal serpent)* | 96 | 6.0 |
| 3 | ドラゴン *(Green dragon)* | 110 | 6.0 |
| 3 | ドラゴンゾンビ *(Dragon zombie)* | 120 | 5.0 |

## Payouts

- The bettor on the winning monster gets level × 10 × odds / 10 G
  (`Colosseum_PayWinner`, `ColosseumMonster_CalcPrize`, `Colosseum_CalcPrize`).
- At time-up, each bettor whose monster is still standing gets 10 × level G
  (`Colosseum_PayTimeUp`).
