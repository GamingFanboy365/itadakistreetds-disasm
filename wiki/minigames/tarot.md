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
| 0 | 0 | 今回　カジノマスに止まった人凸凸 *(Whoever landed here...)* | `Tarot_TargetCurrentPlayer` |
| 0 | 1 | 全員の中から　誰か　ひとり　選ばれた人凸凸 *(A random player...)* | `Tarot_TargetRandomPlayer` |
| 0 | 2 | 現在　トップの人凸凸 *(The current leader...)* | `Tarot_TargetTopPlayers` |
| 0 | 3 | 現在　最下位の人凸凸 *(Whoever is last...)* | `Tarot_TargetLastPlayers` |
| 0 | 4 | ゲームをしている　全ての人凸凸 *(Every player...)* | `Tarot_TargetAllPlayers` |
| 1 | 0 | 持っているお店が　深夜料金になるでしょう。 *(Gets late-night rates.)* | result 4 → card 104 (`CasinoEvt_OneTurnEffect`) |
| 1 | 1 | ハートマークを　もらえるでしょう。 *(Gets a Heart.)* | result 5 → card 107 (`CasinoEvt_Cards6A6B6D`) |
| 1 | 2 | 次にダイスをふる時　%d　の目が出るでしょう。 *(Rolls a %d next time.)* | result 6 → card 108 (`CasinoEvt_OneTurnEffect`) |
| 1 | 3 | 持っているお店が　建設ラッシュになるでしょう。 *(Gets a building boom.)* | result 7 → card 110 (`CasinoEvt_PaperShopsToStraw`) |
| 1 | 4 | 持っているお店が　お休みになります。 *(Closes their shops.)* | result 8 → card 105 (`CasinoEvt_OneTurnEffect`) |
| 1 | 5 | 他人の分け前を　もらえるでしょう。 *(Gets a commission.)* | result 9 → card 109 (`CasinoEvt_Cards6A6B6D`) |
| 1 | 6 | どこかとおくに　飛ばされるでしょう。 *(Is sent far away.)* | result 10 → card 111 (`CasinoEvt_MovePlayersAway`) |
| 1 | 7 | レベル×１０￥　もらえるでしょう。 *(Gets level x 10G.)* | result 11 → card 106 (`CasinoEvt_Cards6A6B6D`) |
