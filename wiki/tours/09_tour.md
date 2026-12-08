# Tour 9: いざ伝説の地へ…　ロトの勇者たいけんツアー

[Wiki index](../README.md) · [All tours](README.md)

| | |
|---|---|
| Tour index | 8 |
| Name | いざ伝説の地へ…　ロトの勇者たいけんツアー (TourMsg 275) |
| Stages | 1 |

## Stages

| Stage | Board | Target | Placing needed | Opponents |
|---|---|---|---|---|
| 1 | [アレフガルド (Alefgard)](../boards/09_alefgard.md) | 25000 G | 優勝 *(1st)* | [ククール (Angelo)](../characters/07_angelo.md), [マリオ (Mario)](../characters/11_mario.md), [りゅうおう (Dragonlord)](../characters/00_dragonlord.md) |

The target replaces the board's default target (`SceneTourMode_Update`
writes it to board data +0x128).

## Rewards

The first time a stage is cleared, the result screen gives these
(`Result_UpdateTourJudge` and the functions it calls; the TourMsg text
is quoted as the ROM has it, with line breaks removed). Clearing it
again gives only the avatar parts, if any.

Stage 1:

- opponent [りゅうおう (Dragonlord)](../characters/00_dragonlord.md): TourMsg 203 「フリープレイで　りゅうおうが選択できるようになりました！ *(The Dragonlord can now be chosen in Free Play!)*」
- board [アレフガルド (Alefgard)](../boards/09_alefgard.md): TourMsg 213 「フリープレイで　アレフガルドが選択できるようになりました！ *(Alefgard can now be chosen in Free Play!)*」
- avatar part: TourMsg 231 「ロトのかぶとを　入手しました！ *(You got Erdrick's Helmet!)*」
- avatar part: TourMsg 232 「ロトのよろいを　入手しました！ *(You got Erdrick Armour!)*」
- TourMsg 263 「決戦クッパ城！　いたスト王座決定戦がプレイできるようになりました！ *(Bowser's Castle! Title Showdown can now be played!)*」
