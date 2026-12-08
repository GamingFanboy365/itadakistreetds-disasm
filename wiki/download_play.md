# Download Play

[Wiki index](README.md)

In a ダウンロード対戦 *(Download Battle)* (download match) the other players join without the game
card. The board is chosen in the lobby; the download scene, `SceneDownload`
(overlay 2), then sets the rules and loads the board (`Download_UpdateState`
calls `Download_SetRules` and `Download_LoadBoardMap`).

## Board choice

The messages about it (`SceneLobbyGroup_Update` in overlay 1 shows W137 and
W138):

| Id | Text |
|---|---|
| W135 | ダウンロード対戦では　ルール設定やともだち以外の対戦相手は　変更できません。 *(Download battles keep the rules and non-friend opponents fixed.)* |
| W136 | また　対戦成績や　ともだちの情報も記録されないので　お気をつけください。 *(Battle records and friend info aren't saved either, so take care.)* |
| W137 | 対戦マップは　次の2つの中から選んでください。 *(Choose a board from these 2.)* |
| W138 | どちらのマップで　遊びますか？ *(Which board will you play?)* |

Two boards are offered: choice 0 sets board data +0x158 (the map id) to 7,
[トロデーン城 (Castle Trodain)](boards/07_castle_trodain.md), and the other
choice to 5, [マリオサーキット (Mario Circuit)](boards/05_mario_circuit.md).

## Rules

`Download_SetRules` (overlay 2) writes fixed rules into board data
`0x021BA624`: the target (+0x128) is 10000 G on map 7 and 18000 G otherwise,
the boards' default targets, and +0x12C..+0x140 get fixed values (1, 0, 1,
0, 0, 0). `Download_LoadBoardMap` then loads the map and the four players.

## Messages about Download Play

| Id | Text |
|---|---|
| W143 | ワイヤレス対戦で　遊んだ場合対戦成績や　いっしょに遊んだ相手の会員カードが更新されます。ダウンロード対戦で　遊んだ場合相手が　いただきストリートDSのDSカードをもっていても　対戦成績やその人の会員カードは　更新されません。また　ルールの変更はできません。 *(In wireless battles, your battle records and your opponents' member cards are updated. In download battles, records and member cards aren't updated, even with a Game Card. You can't change the rules either.)* |
| W158 | 「ダウンロードプレイ」ではDSカードのある・なしによっていちぶ　おとや　見た目のちがうところがあります。ゲームの進行にはえいきょうありませんのでごあんしんください。 *(In DS Download Play, some sounds and visuals differ depending on whether you have the Game Card. This has no effect on the game's progress, so don't worry.)* |

`SceneLobbyGroup_Update` shows W143; `AvatarTradeWl_ShowDownloadPlayNotice`
prints W158.

## Sources

- The ROM, through the functions and messages named above (W = WiFiMsg).
