# The park (main hub)

[Wiki index](README.md)

The main hub is a theme park, `ScenePark` (overlay 1, `ScenePark_Enter` /
`ScenePark_Update`); the other scenes return to it through `ScenePark_Enter`. Its graphics are
`park_main` (`ScenePark_LoadMainGfx`) and a 3D park scene, one of
`park_01`, `park_04` or `park_07.nsbmd` (`Park_Load3DScene`). Every menu shows
a description of the highlighted entry in the message panel at
`0x02246D80`; the hub state is kept at `0x02246B3C` +0x3D8.

Texts below are quoted as the ROM has them, with line breaks and control
codes removed. C = ThemeParkCharaMsg, S = shopMsg, P = ThemeParkSysMsg.

## Greeting

Greeting texts (`ScenePark_Update` shows C1 with `MsgPanel_ShowTypedMsg`):

| Id | Text |
|---|---|
| 0 | いただきストリートへ　ようこそ！ |
| 1 | 今日は　何をして　遊びますか？ |
| 2 | おかえりなさい！ |
| 3 | こんどは　何をして　遊びますか？ |

## Main menu

C4–C10 describe the seven entries. `ScenePark_Update` shows the one for the
entry under the cursor: message id 0x4004 + the cursor at `0x02246F3C` +0x14,
through `MsgPanel_ShowMsg`.

| Entry | Id | Description |
|---|---|---|
| 0 | C4 | かちぬきで　進んでいくひとりで遊ぶ　モードです。 |
| 1 | C5 | 対戦相手や　マップを　自由に選んでひとりで遊ぶ　モードです。 |
| 2 | C6 | ゲームでためたコインで　アイテムを買ったり持っているアイテムに　きがえたりできます。 |
| 3 | C7 | 会員カードの情報や　今までのゲーム成続を見ることが　できます。 |
| 4 | C8 | 他のDSと通信して　対戦や交換をしたりともだちコードを　登録したりできます。 |
| 5 | C9 | いただきストリートの　ゲームの説明を開くことが　できます。 |
| 6 | C10 | ゲームデータを　セーブしたりゲームを終了したり　できます。 |

## Sub-menus

| Menu | Code | Entries | Descriptions |
|---|---|---|---|
| Shop (きせかえショップ) | `Park_ShopMenuInput` | 4: buy, sell, dress up, leave | S6–S9 |
| Data | `Park_DataMenuInput` | 6 | C11–C16 |
| Data → records | `Park_RecordsMenuInput` | 2 | C17–C18 |
| Data → collection | `Park_CollectionMenuInput` | 3 | C19–C21; C22 when an entry is not yet open |
| Communication | `Park_CommMenuInput` | 5 | C23–C29 (friend-code submenu C27–C28) |
| Help | `Park_HelpMenuInput` | 6 | C54–C58, C16 |

Data menu:

| Id | Text |
|---|---|
| 11 | あなたの会員カードの　記録を見たりコメントを編集したり　できます。 |
| 12 | ともだちの会員カードの　記録を見たり会員カードを　消したりできます。 |
| 13 | 今までにプレイした　ゲームの成続を見ることが　できます。 |
| 14 | 今までに手に入れた　アイテムを見ることが　できます。 |
| 15 | いろいろなコレクションを　見ることができます。 |
| 16 | メインメニューに　もどります。 |

Records and collection:

| Id | Text |
|---|---|
| 17 | キャラクターひとりひとりのゲーム成続を　見ることができます。 |
| 18 | いろいろな項目の　ベストテンを見ることができます。 |
| 19 | ゲームに登場している　キャラクターの詳細や表情などを　見ることができます。 |
| 20 | ゲーム中で引いた　チャンスカードを見ることが　できます。 |
| 21 | ゲーム中で流れる　BGMを開くことが　できます。 |
| 22 | ゴメンなさい！まだ　選ぶことが　できないんです。 |

Help (the rule explanations):

| Id | Text |
|---|---|
| 54 | いただきストリートの基本的なルールを　説明します。 |
| 55 | いただきストリートで売り買いするお店について　説明します。 |
| 56 | いただきストリートで　お金を増やすために大切な「株」について　説明します。 |
| 57 | 大きくもうけるための　株を使ったテクニックを　おしえます！ |
| 58 | お店がないときでも　もうけることができるテクニックを　おしえます！ |

Shop:

| Id | Text |
|---|---|
| 0 | きせかえショップに　ようこそ！ |
| 1 | ここでは　ゲームでためたコインでアイテムを買ったり　売ったりできるの。 |
| 2 | あなたの　持っているアイテムにきがえることも　できるわよ。 |
| 3 | 今日は　どんな　ご用かしら？ |
| 4 | 他に　何かご用は　あるかしら？ |
| 5 | ありがとうございました。また　きてね。 |
| 6 | ゲーム中にためた　コインでアイテムを　買うことが　できるわ。 |
| 7 | あなたが持っている　アイテムを売ってコインに　換えることが　できるわ。 |
| 8 | あなたの持っている　アイテムにきがえることが　できるわ。 |
| 9 | きせかえショップを　やめてメインメニューに　もどるわ。 |

The collection entry for BGM (C21) is one of the things Tour mode opens
(TourMsg 266; see [Tour mode](tours/README.md#rewards-and-unlocks)), and so
are additions to the shop lineup (TourMsg 264).

## Saving and quitting

The save and quit texts (`Park_SaveAndAskContinue` shows C60–C62 and C65,
`Park_SayQuitting` C69):

| Id | Text |
|---|---|
| 59 | セーブデータを上書きします。　よろしいですか？ |
| 60 | セーブ中です。でんげんを切らずに　お待ちください。 |
| 61 | セーブが　かんりょうしました！ |
| 62 | このままゲームを　つづけますか？ |
| 63 | セーブせずに終了すると　前にセーブしたところまで　もどっちゃいますよ。 |
| 64 | それでもセーブせずに　終了しますか？ |
| 65 | おつかれさまでした！また　遊びましょうね！ |
| 69 | あれ　やめちゃうんですね。 |

C66–C68 are the questions about resuming a suspended game.
`Park_NoSuspendData` shows C70 or C71, which say that the Tour mode or Free
Play suspend data has been lost.

## First visit

`SceneParkWelcome` (P173 onward) registers the player's member card: a name (`SceneNewMemberName`,
P191), a gender (`Park_PickGender`, P193/P194), a face (`Park_ConfirmFace`,
P196), one of three hairstyles (`Park_PickHairstyle`) and one of three
outfits (`Park_PickOutfit`). `Park_ConfirmRegistration` stores them at
`0x021BBC94` (name) and `0x021BBCA4` (avatar).

## Low battery

`Park_CheckLowBattery` shows P202 when `GameData_ShouldWarnLowBattery`
reports a low battery and `0x021BA624` +0x124 is not yet set, then sets it:

> でんちが　なくなってきました。このまま　ゲームを[2F9]けると　とちゅうででんげんが　切れるかもしれません。はやめのじゅうでんを　おすすめします。

## Sources

- The ROM, through the functions and messages named above.
