# 銀のタロット

[Wiki index](../README.md) · [All minigames](README.md)

Overlay 22, files under `/casino/casino4/`, casinoMsg 115–201.

Thirteen cards (13 records of 0x34 bytes at `0x02255BC0`: byte 0 sprite cell,
byte 1 group, byte 2 index, a UTF-16 caption from +4) are shuffled and laid
out (`Tarot_ShuffleCards`), and a card is picked from each group (`Tarot_PickCard` stores it by group). The group 0
card decides who is affected (`Tarot_Target*`), the group 1 card what happens:
`Tarot_SetResultCard` stores 4 + index as the casino result.

The captions are quoted as stored. 凸 is the UTF-16 stand-in that
`Font_Utf16ToGlyph` turns into glyph 0x15F (see [font.md](../../docs/formats/font.md)).

| Group | Index | Caption | Effect |
|---|---|---|---|
| 0 | 0 | 今回　カジノマスに止まった人凸凸 | `Tarot_TargetCurrentPlayer` |
| 0 | 1 | 全員の中から　誰か　ひとり　選ばれた人凸凸 | `Tarot_TargetRandomPlayer` |
| 0 | 2 | 現在　トップの人凸凸 | `Tarot_TargetTopPlayers` |
| 0 | 3 | 現在　最下位の人凸凸 | `Tarot_TargetLastPlayers` |
| 0 | 4 | ゲームをしている　全ての人凸凸 | `Tarot_TargetAllPlayers` |
| 1 | 0 | 持っているお店が　深夜料金になるでしょう。 | result 4 → card 104 (`CasinoEvt_OneTurnEffect`) |
| 1 | 1 | ハートマークを　もらえるでしょう。 | result 5 → card 107 (`CasinoEvt_Cards6A6B6D`) |
| 1 | 2 | 次にダイスをふる時　%d　の目が出るでしょう。 | result 6 → card 108 (`CasinoEvt_OneTurnEffect`) |
| 1 | 3 | 持っているお店が　建設ラッシュになるでしょう。 | result 7 → card 110 (`CasinoEvt_PaperShopsToStraw`) |
| 1 | 4 | 持っているお店が　お休みになります。 | result 8 → card 105 (`CasinoEvt_OneTurnEffect`) |
| 1 | 5 | 他人の分け前を　もらえるでしょう。 | result 9 → card 109 (`CasinoEvt_Cards6A6B6D`) |
| 1 | 6 | どこかとおくに　飛ばされるでしょう。 | result 10 → card 111 (`CasinoEvt_MovePlayersAway`) |
| 1 | 7 | レベル×１０￥　もらえるでしょう。 | result 11 → card 106 (`CasinoEvt_Cards6A6B6D`) |
