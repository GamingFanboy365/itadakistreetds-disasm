# 死の火山 (Mt. Magmageddon)

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | 死の火山 |
| English name | Mt. Magmageddon |
| Series | Dragon Quest |
| Map id | 8 |
| Map data | overlay 12, header at `0x0224ffa8` |
| Map select | slot 4 of 14 (table `0x0223524A` in overlay 1) |
| Opened in Free Play by | [Tour 5: メロメロ！　美人だらけのいたストツアー](../tours/05_tour.md) stage 1, first clear |
| Districts | 8 |
| Squares | 59 |
| Default target | 20000 G |
| Starting cash | 2000 G |
| Salary | 250 G + 150 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–7 |

## Map select text

ThemeParkSysMsg 28, shown under the map select screen for this board (`MapSelect_MoveCursor`: ThemeParkSysMsg 27 + `0x0223522E`[slot] in overlay 1), with line breaks removed:

> ドラゴンクエストⅤに登場する　火山のなかのとてもあつい　洞くつ。止まるたびに　マップが4つに　分かれたりもとに　もどったりする「火山噴火スイッチ」が勝負の　カギをにぎる。

## Districts

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | 炎の爪 | 4 |
| 1 | マグマの杖 | 4 |
| 2 | 炎のたて | 4 |
| 3 | 聖なる種火 | 4 |
| 4 | 炎のリング | 4 |
| 5 | 炎のブーメラン | 4 |
| 6 | 炎のよろい | 4 |
| 7 | 炎の剣 | 4 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード | 2 |
| 1 | ハート | 2 |
| 2 | ダイヤ | 2 |
| 3 | クローバー | 2 |
| 5 | ラッキー | 1 |
| 7 | チャンスカード | 1 |
| 8 | 休日 | 1 |
| 9 | ぎんこう | 1 |
| 10 | カジノ | 1 |
| 11 | お店 | 27 |
| 12 | 空き地 | 5 |
| 15 | 旅の扉 | 6 |
| 17 | 火山噴火スイッチ | 4 |
| 18 | ようがんまじん | 4 |

## Notes

- The board has a second set of square links, which the code switches to
  (`BoardMapObj_GetExitMask` keeps its link-set argument only for maps 2, 6,
  8 and 11; see [board format](../../docs/formats/board.md#link-table-12-bytes-per-square)).

## Tour mode

- [Tour 5: メロメロ！　美人だらけのいたストツアー](../tours/05_tour.md) stage 1 (target 15000 G)
