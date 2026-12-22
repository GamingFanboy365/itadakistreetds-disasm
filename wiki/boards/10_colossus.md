# 魔神像 (Colossus)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | 魔神像 *(Colossus)* |
| English name | Colossus |
| Series | Dragon Quest |
| Map id | 10 |
| Map data | overlay 14, header at `0x0224edd4` |
| Map select | slot 3 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | [Tour 3: どきどき！　ホラーアドベンチャーツアー *(Thrills! Horror Adventure Tour)*](../tours/03_tour.md) stage 2, first clear |
| Districts | 10 |
| Squares | 60 |
| Default target | 20000 G |
| Starting cash | 2000 G |
| Salary | 300 G + 150 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–7 |

## Map select text

ThemeParkSysMsg 31, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> DQⅣに登場する天高く　そびえたつ像。中は　まもののすみかになっているが　この像が歩くというウワサも。はなれ小島を利用してマークを集める事が勝利への　ちか道！？
>
> *A giant statue from DQ IV, said to walk. Using the island to collect suits may be a shortcut!*

## Districts

Each district's shops, prices and name are covered in [the districts of this board](../districts/10_colossus.md).

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | はら *(Belly)* | 4 |
| 1 | みぎて *(Right Hand)* | 4 |
| 2 | みぎうで *(Right Arm)* | 4 |
| 3 | みぎむね *(Right Chest)* | 4 |
| 4 | あたま *(Head)* | 4 |
| 5 | ひだりむね *(Left Chest)* | 4 |
| 6 | ひだりうで *(Left Arm)* | 4 |
| 7 | ひだりて *(Left Hand)* | 4 |
| 8 | みぎあし *(Right Leg)* | 4 |
| 9 | ひだりあし *(Left Leg)* | 4 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード *(Spade)* | 2 |
| 1 | ハート *(Heart)* | 2 |
| 2 | ダイヤ *(Diamond)* | 2 |
| 3 | クローバー *(Club)* | 2 |
| 6 | 超ラッキー *(Boom)* | 1 |
| 7 | チャンスカード *(Venture)* | 1 |
| 8 | 休日 *(Take-a-break)* | 1 |
| 9 | ぎんこう *(Bank)* | 1 |
| 11 | お店 *(Shop)* | 40 |
| 14 | ダイス *(Roll-on)* | 1 |
| 15 | 旅の扉 *(Backstreet)* | 6 |
| 19 | 大砲 *(Cannon)* | 1 |

## Tour mode

- [Tour 3: どきどき！　ホラーアドベンチャーツアー *(Thrills! Horror Adventure Tour)*](../tours/03_tour.md) stage 2 (target 15000 G)
