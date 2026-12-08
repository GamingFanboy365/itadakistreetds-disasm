# Tour 8: ふたたびぼうけんへ！　伝説のヒーローツアー

[Wiki index](../README.md) · [All tours](README.md)

| | |
|---|---|
| Tour index | 7 |
| Name | ふたたびぼうけんへ！　伝説のヒーローツアー (TourMsg 274) |
| Stages | 2 |

## Stages

| Stage | Board | Target | Placing needed | Opponents |
|---|---|---|---|---|
| 1 | [ヨッシーアイランド (Yoshi's Island)](../boards/01_yoshi_s_island.md) | 18000 G | 優勝 *(1st)* | [マリオ (Mario)](../characters/11_mario.md), [キノピオ (Toad)](../characters/20_toad.md), [クリフト (Kiryl)](../characters/03_kiryl.md) |
| 2 | [スーパーマリオブラザーズ (Super Mario Bros.)](../boards/03_super_mario_bros.md) | 22000 G | 優勝 *(1st)* | [マリオ (Mario)](../characters/11_mario.md), [ワルイージ (Waluigi)](../characters/19_waluigi.md), [ゼシカ (Jessica)](../characters/06_jessica.md) |

The target replaces the board's default target (`SceneTourMode_Update`
writes it to board data +0x128).

## Rewards

The first time a stage is cleared, the result screen gives these
(`Result_UpdateTourJudge` and the functions it calls; the TourMsg text
is quoted as the ROM has it, with line breaks removed). Clearing it
again gives only the avatar parts, if any.

Stage 1:

- nothing

Stage 2:

- opponent [ゼシカ (Jessica)](../characters/06_jessica.md): TourMsg 202 「フリープレイで　ゼシカが選択できるようになりました！ *(Jessica can now be chosen in Free Play!)*」
- board [スーパーマリオブラザーズ (Super Mario Bros.)](../boards/03_super_mario_bros.md): TourMsg 212 「フリープレイで　スーパーマリオブラザーズが選択できるようになりました！ *(Super Mario Bros. can now be chosen in Free Play!)*」
- avatar part: TourMsg 229 「パックンフラワーを　入手しました！ *(You got a Piranha Plant!)*」
- avatar part: TourMsg 230 「土管スーツを　入手しました！ *(You got a Warp Pipe Suit!)*」
- once [Tour 7](07_tour.md) is also cleared: TourMsg 262 「いざ伝説の地へ…　ロトの勇者たいけんツアーがプレイできるようになりました！ *(To Legend's Land! Erdrick Tour can now be played!)*」, TourMsg 264 「きせかえショップの　ラインナップがついかされました！ *(The Dress-Up Shop has new items in stock!)*」
