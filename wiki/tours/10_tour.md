# Tour 10: 決戦クッパ城！　いたスト王座決定戦

[Wiki index](../README.md) · [All tours](README.md)

| | |
|---|---|
| Tour index | 9 |
| Name | 決戦クッパ城！　いたスト王座決定戦 (TourMsg 276) |
| Stages | 1 |

## Stages

| Stage | Board | Target | Placing needed | Opponents |
|---|---|---|---|---|
| 1 | [クッパ城 (Bowser's Castle)](../boards/02_bowser_s_castle.md) | 25000 G | 優勝 | [ピーチ (Peach)](../characters/13_peach.md), [ゼシカ (Jessica)](../characters/06_jessica.md), [クッパ (Bowser)](../characters/16_bowser.md) |

The target replaces the board's default target (`SceneTourMode_Update`
writes it to board data +0x128).

## Rewards

The first time a stage is cleared, the result screen gives these
(`Result_UpdateTourJudge` and the functions it calls; the TourMsg text
is quoted as the ROM has it, with line breaks removed). Clearing it
again gives only the avatar parts, if any.

Stage 1:

- opponent [クッパ (Bowser)](../characters/16_bowser.md): TourMsg 204 「フリープレイで　クッパが選択できるようになりました！」
- board [クッパ城 (Bowser's Castle)](../boards/02_bowser_s_castle.md): TourMsg 214 「フリープレイで　クッパ城が選択できるようになりました！」
- avatar part: TourMsg 233 「クッパキャップを　入手しました！」
- avatar part: TourMsg 234 「クッパスーツを　入手しました！」
- TourMsg 264 「きせかえショップの　ラインナップがついかされました！」, TourMsg 266 「コレクションに　BGMコレクションがついかされました！」
