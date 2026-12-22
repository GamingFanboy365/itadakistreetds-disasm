# 死の火山 (Mt. Magmageddon)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | 死の火山 *(Mt. Magmageddon)* |
| English name | Mt. Magmageddon |
| Series | Dragon Quest |
| Map id | 8 |
| Map data | overlay 12, header at `0x0224ffa8` |
| Map select | slot 4 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | [Tour 5: メロメロ！　美人だらけのいたストツアー *(Smitten! The Beauties' Tour)*](../tours/05_tour.md) stage 1, first clear |
| Districts | 8 |
| Squares | 59 |
| Default target | 20000 G |
| Starting cash | 2000 G |
| Salary | 250 G + 150 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–7 |

## Map select text

ThemeParkSysMsg 28, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> ドラゴンクエストⅤに登場する　火山のなかのとてもあつい　洞くつ。止まるたびに　マップが4つに　分かれたりもとに　もどったりする「火山噴火スイッチ」が勝負の　カギをにぎる。
>
> *A hot volcano cave from DQ V. The Eruption Switch, which splits the board in four and back, is key!*

## Districts

Each district's shops, prices and name are covered in [the districts of this board](../districts/08_mt_magmageddon.md).

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | 炎の爪 *(Fire Claw)* | 4 |
| 1 | マグマの杖 *(Magma Staff)* | 4 |
| 2 | 炎のたて *(Flame Shield)* | 4 |
| 3 | 聖なる種火 *(Holy Embers)* | 4 |
| 4 | 炎のリング *(Circle of Fire)* | 4 |
| 5 | 炎のブーメラン *(Flame Boomerang)* | 4 |
| 6 | 炎のよろい *(Flame Armour)* | 4 |
| 7 | 炎の剣 *(Fire Blade)* | 4 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード *(Spade)* | 2 |
| 1 | ハート *(Heart)* | 2 |
| 2 | ダイヤ *(Diamond)* | 2 |
| 3 | クローバー *(Club)* | 2 |
| 5 | ラッキー *(Boon)* | 1 |
| 7 | チャンスカード *(Venture)* | 1 |
| 8 | 休日 *(Take-a-break)* | 1 |
| 9 | ぎんこう *(Bank)* | 1 |
| 10 | カジノ *(Arcade)* | 1 |
| 11 | お店 *(Shop)* | 27 |
| 12 | 空き地 *(Vacant Plot)* | 5 |
| 15 | 旅の扉 *(Backstreet)* | 6 |
| 17 | 火山噴火スイッチ *(Eruption Switch)* | 4 |
| 18 | ようがんまじん *(Magmalice)* | 4 |

## Notes

- The board has a second set of square links, which the code switches to
  (`BoardMapObj_GetExitMask` keeps its link-set argument only for maps 2, 6,
  8 and 11; see [board format](../../docs/formats/board.md#link-table-12-bytes-per-square)).

## Tour mode

- [Tour 5: メロメロ！　美人だらけのいたストツアー *(Smitten! The Beauties' Tour)*](../tours/05_tour.md) stage 1 (target 15000 G)
