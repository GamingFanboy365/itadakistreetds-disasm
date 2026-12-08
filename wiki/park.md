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
| 0 | いただきストリートへ　ようこそ！ *(Welcome to Fortune Street!)* |
| 1 | 今日は　何をして　遊びますか？ *(What would you like to play today?)* |
| 2 | おかえりなさい！ *(Welcome back!)* |
| 3 | こんどは　何をして　遊びますか？ *(What would you like to play next?)* |

## Main menu

C4–C10 describe the seven entries. `ScenePark_Update` shows the one for the
entry under the cursor: message id 0x4004 + the cursor at `0x02246F3C` +0x14,
through `MsgPanel_ShowMsg`.

| Entry | Id | Description |
|---|---|---|
| 0 | C4 | かちぬきで　進んでいくひとりで遊ぶ　モードです。 *(A solo mode where you advance by winning.)* |
| 1 | C5 | 対戦相手や　マップを　自由に選んでひとりで遊ぶ　モードです。 *(A solo mode where you freely choose your rivals and board.)* |
| 2 | C6 | ゲームでためたコインで　アイテムを買ったり持っているアイテムに　きがえたりできます。 *(Buy items with coins from games, or dress up in items you have.)* |
| 3 | C7 | 会員カードの情報や　今までのゲーム成績を見ることが　できます。 *(See your member card's info and your game records so far.)* |
| 4 | C8 | 他のDSと通信して　対戦や交換をしたりともだちコードを　登録したりできます。 *(Link with other DS systems to play or trade, or register friend codes.)* |
| 5 | C9 | いただきストリートの　ゲームの説明を聞くことが　できます。 *(Hear how to play Fortune Street.)* |
| 6 | C10 | ゲームデータを　セーブしたりゲームを終了したり　できます。 *(Save your game data or quit the game.)* |

## Sub-menus

| Menu | Code | Entries | Descriptions |
|---|---|---|---|
| Shop (きせかえショップ *(Dress-Up Shop)*) | `Park_ShopMenuInput` | 4: buy, sell, dress up, leave | S6–S9 |
| Data | `Park_DataMenuInput` | 6 | C11–C16 |
| Data → records | `Park_RecordsMenuInput` | 2 | C17–C18 |
| Data → collection | `Park_CollectionMenuInput` | 3 | C19–C21; C22 when an entry is not yet open |
| Communication | `Park_CommMenuInput` | 5 | C23–C29 (friend-code submenu C27–C28) |
| Help | `Park_HelpMenuInput` | 6 | C54–C58, C16 |

Data menu:

| Id | Text |
|---|---|
| 11 | あなたの会員カードの　記録を見たりコメントを編集したり　できます。 *(See your member card's records or edit its comment.)* |
| 12 | ともだちの会員カードの　記録を見たり会員カードを　消したりできます。 *(See your friends' card records or erase member cards.)* |
| 13 | 今までにプレイした　ゲームの成績を見ることが　できます。 *(See the records of the games you've played.)* |
| 14 | 今までに手に入れた　アイテムを見ることが　できます。 *(See the items you've collected so far.)* |
| 15 | いろいろなコレクションを　見ることができます。 *(See all sorts of collections.)* |
| 16 | メインメニューに　もどります。 *(Go back to the main menu.)* |

Records and collection:

| Id | Text |
|---|---|
| 17 | キャラクターひとりひとりのゲーム成績を　見ることができます。 *(See each character's game records.)* |
| 18 | いろいろな項目の　ベストテンを見ることができます。 *(See the Top 10 in all sorts of categories.)* |
| 19 | ゲームに登場している　キャラクターの詳細や表情などを　見ることができます。 *(See details, expressions and more for the characters in the game.)* |
| 20 | ゲーム中で引いた　チャンスカードを見ることが　できます。 *(See the venture cards you've drawn in games.)* |
| 21 | ゲーム中で流れる　BGMを聞くことが　できます。 *(Listen to the music played in games.)* |
| 22 | ゴメンなさい！まだ　選ぶことが　できないんです。 *(Sorry! You can't choose that yet.)* |

Help (the rule explanations):

| Id | Text |
|---|---|
| 54 | いただきストリートの基本的なルールを　説明します。 *(I'll explain the basic rules of Fortune Street.)* |
| 55 | いただきストリートで売り買いするお店について　説明します。 *(I'll explain the shops you buy and sell in Fortune Street.)* |
| 56 | いただきストリートで　お金を増やすために大切な「株」について　説明します。 *(I'll explain stocks, the key to making money in Fortune Street.)* |
| 57 | 大きくもうけるための　株を使ったテクニックを　おしえます！ *(I'll teach you how to make big money with stocks!)* |
| 58 | お店がないときでも　もうけることができるテクニックを　おしえます！ *(I'll teach you how to make money even without shops!)* |

Shop:

| Id | Text |
|---|---|
| 0 | きせかえショップに　ようこそ！ *(Welcome to the Dress-Up Shop!)* |
| 1 | ここでは　ゲームでためたコインでアイテムを買ったり　売ったりできるの。 *(Here you can buy and sell items using coins you've saved in games.)* |
| 2 | あなたの　持っているアイテムにきがえることも　できるわよ。 *(You can also dress up in items you have.)* |
| 3 | 今日は　どんな　ご用かしら？ *(What can I do for you today?)* |
| 4 | 他に　何かご用は　あるかしら？ *(Anything else I can do for you?)* |
| 5 | ありがとうございました。また　きてね。 *(Thank you! Come again!)* |
| 6 | ゲーム中にためた　コインでアイテムを　買うことが　できるわ。 *(Buy items with the coins you've saved in games.)* |
| 7 | あなたが持っている　アイテムを売ってコインに　換えることが　できるわ。 *(Sell items you have and turn them into coins.)* |
| 8 | あなたの持っている　アイテムにきがえることが　できるわ。 *(Dress up in items you have.)* |
| 9 | きせかえショップを　やめてメインメニューに　もどるわ。 *(Leave the Dress-Up Shop and go back to the main menu.)* |

The collection entry for BGM (C21) is one of the things Tour mode opens
(TourMsg 266; see [Tour mode](tours/README.md#rewards-and-unlocks)), and so
are additions to the shop lineup (TourMsg 264).

## Saving and quitting

The save and quit texts (`Park_SaveAndAskContinue` shows C60–C62 and C65,
`Park_SayQuitting` C69):

| Id | Text |
|---|---|
| 59 | セーブデータを上書きします。　よろしいですか？ *(Overwrite your save data. OK?)* |
| 60 | セーブ中です。でんげんを切らずに　お待ちください。 *(Saving... Please don't turn off the power.)* |
| 61 | セーブが　かんりょうしました！ *(Save complete!)* |
| 62 | このままゲームを　つづけますか？ *(Keep playing?)* |
| 63 | セーブせずに終了すると　前にセーブしたところまで　もどっちゃいますよ。 *(If you quit without saving, you'll return to where you last saved.)* |
| 64 | それでもセーブせずに　終了しますか？ *(Quit without saving anyway?)* |
| 65 | おつかれさまでした！また　遊びましょうね！ *(Thanks for playing! Let's play again!)* |
| 69 | あれ　やめちゃうんですね。 *(Oh, you're stopping?)* |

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

> でんちが　なくなってきました。このまま　ゲームを続けると　とちゅうででんげんが　切れるかもしれません。はやめのじゅうでんを　おすすめします。
>
> *The battery is running low. If you keep playing, the power may go off partway through. We recommend charging it soon.*

## Sources

- The ROM, through the functions and messages named above.
