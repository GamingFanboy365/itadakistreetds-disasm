# Tour 1: トロデーンで　遊んでーんツアー

[Wiki index](../README.md) · [All tours](README.md)

| | |
|---|---|
| Tour index | 0 |
| Name | トロデーンで　遊んでーんツアー (TourMsg 267) |
| Stages | 1 |

## Stages

| Stage | Board | Target | Placing needed | Opponents |
|---|---|---|---|---|
| 1 | [トロデーン城 (Castle Trodain)](../boards/07_castle_trodain.md) | 12000 G | ３位以上 *(Top 3)* | [スライム (Slime)](../characters/10_slime.md), [キノピオ (Toad)](../characters/20_toad.md), [ももんじゃ (Platypunk)](../characters/09_platypunk.md) |

The target replaces the board's default target (`SceneTourMode_Update`
writes it to board data +0x128).

## Rewards

The first time a stage is cleared, the result screen gives these
(`Result_UpdateTourJudge` and the functions it calls; the TourMsg text
is quoted as the ROM has it, with line breaks removed). Clearing it
again gives only the avatar parts, if any.

Stage 1:

- opponent [ももんじゃ (Platypunk)](../characters/09_platypunk.md): TourMsg 193 「フリープレイで　ももんじゃが選択できるようになりました！ *(Platypunk can now be chosen in Free Play!)*」
- avatar part: TourMsg 215 「スライムマスクを　入手しました！ *(You got a Slime Mask!)*」
- avatar part: TourMsg 216 「スライムスーツを　入手しました！ *(You got a Slime Suit!)*」
- TourMsg 255 「ヨッシーの　ワクワクおさんぽツアーがプレイできるようになりました！ *(Yoshi's Exciting Stroll Tour can now be played!)*」
