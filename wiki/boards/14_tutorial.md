# スーパーキノコ

[Wiki index](../README.md) · [All boards](README.md)

| | |
|---|---|
| Name in the ROM | スーパーキノコ |
| Map id | 14 |
| Map data | overlay 18, header at `0x0224e9cc` |
| Map select | not in the map select table (`0x0223524A` in overlay 1) |
| Districts | 5 |
| Squares | 30 |
| Default target | 15000 G |
| Starting cash | 1500 G |
| Salary | 300 G + 300 G per level above 1 (+ a tenth of shop value) |
| Dice | 1–6 |

## Districts

| # | Name in the ROM | Squares |
|---|---|---|
| 0 | しいたけ | 4 |
| 1 | まつたけ | 4 |
| 2 | エリンギ | 4 |
| 3 | えのき | 4 |
| 4 | しめじ | 4 |

## Squares by type

| Type | Label in the ROM | Count |
|---|---|---|
| 0 | スペード | 1 |
| 1 | ハート | 1 |
| 2 | ダイヤ | 1 |
| 3 | クローバー | 1 |
| 5 | ラッキー | 1 |
| 7 | チャンスカード | 1 |
| 8 | 休日 | 1 |
| 9 | ぎんこう | 1 |
| 10 | カジノ | 1 |
| 11 | お店 | 19 |
| 12 | 空き地 | 1 |
| 13 | 株屋 | 1 |

## Use: the tutorial board

The game uses this map for the rule tutorials started from the park:

- `ScenePark_Update` (overlay 1) stores the chosen entry of a five-entry
  menu (0–4) at board data +0x114, sets the u16 at board data +0x10A to 4,
  sets the four players to character ids 0x19 (the player's avatar), 13
  (ピーチ), 10 (スライム) and 15 (ヨッシー), then loads map 14
  (`Overlay_LoadEntry(0x1A)`, `BoardMap_Load`) and copies its default target
  into the target amount.
- With board data +0x10A at 4, `SceneBoard_Init` passes board data +0x114 to
  `Board_SetTutorialIndex` (stored at `0x02228CD8` +0x200), and
  `Board_UpdateState` calls `BoardScript_Start(0, that index)`, which loads
  `/script/tutorial/rule00.bin`–`rule04.bin`
  ([formats/bin.md](../../docs/formats/bin.md)).

It is not one of the 14 entries in the map select table (`0x0223524A` in
overlay 1). No outside source checked here describes a board by this name.
