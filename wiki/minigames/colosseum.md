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

## How they fight

A fight lasts up to four rounds. In each round every monster draws one of its ten actions.

| Monster | Attack | Speed | Ten actions | Special |
|---|---|---|---|---|
| キャタピラー *(Killerpillar)* | 30 | 1 | attack 8, terrific blow 1, miss 1 | – |
| ギズモ *(Cumaulus)* | 24 | 2 | attack 5, terrific blow 1, miss 1, メラ *(Frizz)* 3 | – |
| おばけきのこ *(Funghoul)* | 24 | 1 | attack 5, terrific blow 2, miss 1, sweet breath 2 (always opens with sweet breath, then terrific blow) | takes 1.7 times the damage from spells |
| さまようよろい *(Restless armour)* | 30 | 0 | attack 7, terrific blow 2, miss 1 | – |
| ゴーレム *(Golem)* | 30 | 0 | attack 8, terrific blow 1, miss 1 | – |
| はぐれメタル *(Liquid metal slime)* | 18 | 3 | attack 4, terrific blow 1, miss 1, ギラ *(Sizz)* 4 | takes only 1 or 2 from attacks and breath, nothing from spells; a terrific blow does full but undoubled damage |
| キメラ *(Chimaera)* | 28 | 1 | attack 5, terrific blow 2, miss 1, fire breath 2 | – |
| しりょうのきし *(Skeleton soldier)* | 31 | 2 | attack 6, terrific blow 2, miss 1, ホイミ *(Heal)* 1 | – |
| やまたのおろち *(Orochi)* | 48 | 1 | attack 5, terrific blow 1, miss 1, fire breath 3 | may act twice in a round (1 chance in 2) |
| サラマンダー *(Infernal serpent)* | 72 | 2 | attack 5, terrific blow 1, miss 1, fire breath 3 | – |
| ドラゴン *(Green dragon)* | 54 | 1 | attack 5, terrific blow 1, miss 1, fire breath 3 | – |
| ドラゴンゾンビ *(Dragon zombie)* | 56 | 0 | attack 4, terrific blow 2, miss 1, blizzard breath 3 | – |

- **Speed:** the order in a round goes by speed × 30 plus a random 0–29, so a faster monster always acts first and only equals swap places.
- **Attack:** the damage is the attack value, give or take about 15%. A terrific blow doubles it.
- **Frizz** does about 12, **Sizz** about 20. **Fire breath** and **blizzard breath** do about 24 to every other monster. All vary by about 10%.
- **Heal** gives the monster back 30 hit points, up to its full amount.
- **Sweet breath** puts each other monster to sleep 1 time in 4. A sleeper has 2 chances in 3 to wake each turn and always wakes by the third.

The Liquid metal slime has only 3 hit points: one terrific blow finishes it, while ordinary attacks need two or three hits.

In the record, +0x18 is the attack, +0x1C the speed, +0x20 the ten actions, +0x48 the fixed actions of the four rounds (10 = draw one of the ten) and +0x58 the special trait.

## Payouts

- The bettor on the winning monster gets level × 10 × odds / 10 G
  (`Colosseum_PayWinner`, `ColosseumMonster_CalcPrize`, `Colosseum_CalcPrize`).
- At time-up, each bettor whose monster is still standing gets 10 × level G
  (`Colosseum_PayTimeUp`).
