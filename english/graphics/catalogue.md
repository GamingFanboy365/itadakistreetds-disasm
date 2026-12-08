# Graphics with Japanese text drawn in

Every graphic in the ROM was checked by eye for Japanese text drawn into its
pixels: all 77 background tile sets (`.icg`), both as raw tile sheets and
through every map (`.isc`) the extractor can pair with them, all 241 sprite sets (`.knce` / `.knch`), every texture of the 3D files
(`.nsbmd`, loose and inside the containers), the board-square textures
(`masu/*.tximg`) and the 100 chance-card pictures. The list below is what has
to be redrawn (or deliberately left) for an English version.

How it was read: `make assets` (bring your own ROM) writes every map, sprite
cell and texture to `build/assets/`; tile sets were also read as raw tile
sheets (`*.tiles.png`), which show tiles no rendered map uses. Text is copied
as drawn; `·` separates labels. Where a label could not be read for certain the
entry says so. Text the game prints at run time with its fonts (message
windows, names, numbers) is not a graphic and is not listed; it lives in the
`.itms` message files.

Editing: backgrounds with `tools/gfxedit.py export-map` / `import-map`
(or `export-sheet` for a whole tile set), sprites with `export-sheet` on the
`.knch`; PNGs saved under `english/graphics/` are imported by `make english`
(see [the README](../README.md)). Sprites whose file is only a `.knce` carry
their tiles inside it, and there is no import for those. The words in 3D
textures are redrawn by `english/tools/textures.py` from `textures.cfg`.

## Background tile sets (`.icg`)

Paths are under the ROM's `files/`. "Maps" are the `.isc` files in the same
directory that show the text.

| Tile set | Maps | Text |
|---|---|---|
| `Other_scene/avatar_select/avaex_bg_00.icg` | avaex_bg_04 (a sheet the code copies bands of; also avaex_bg_00, 05) | あたま · からだ · て · そのた · 持っている · 持っていない; also 何を　わたしますか？ in tiles no map names |
| `Other_scene/avatar_select/avaex_bg_01.icg` | avaex_bg_03, avaex_bg_06 (also avaex_bg_01, 02) | にわたすアイテム · からもらうアイテム |
| `Other_scene/avatar_trade/atrade_bg_s.icg` | atrade_bg_s01_dw / _wf / _wl | ダウンロードプレイ · ワイヤレス通信 · Wi-Fi通信 |
| `Other_scene/avatar_trade/atrade_bg_u.icg` | atrade_bg_u00_trade1, atrade_bg_u00_wait_member | 交換相手を　選んでね · 対戦メンバー |
| `Other_scene/collection/colle_bg_04_01.icg` | colle_bg_04_01 | あたま · からだ · て · そのた · アイテムコレクション · 持っている · 持っていない; also `No. 9 アバターパーツアアア` and a row of repeated ア followed by repeated 料 |
| `Other_scene/colle_other/colle_other_bg.icg` | colle_other_bg, colle_other_bg_1 | キャラクター紹介 · 名前 · 表情 · 曲名 · 残り (Latin: No., /100) |
| `Other_scene/free_char_select/fr_bg.icg` | fr_bg_1, fr_bg_char | キャラクター紹介 |
| `Other_scene/lobby/lobby_bg_u.icg` | lobby_bg_u0, lobby_bg_u1 | 対戦できる相手 · 通信エラー! · 通信が　切断されました · 対戦相手選択 · ロビー選択 |
| `Other_scene/member_card/kaiin_bg.icg` | kaiin_bg_2 | プレイ時間 · 所持コイン · 枚 · 所持アイテム · 種 · クリアしたツアー · コメント |
| `Other_scene/name_input/name_bg.icg` | name_bg_3 | 名前 |
| `Other_scene/name_input/name_main_bg.icg` | name_hiragana, name_katakana (name_alphabet is Latin) | tabs かな · カナ · 英数 · 記号 · 空白, and every key of the hiragana and katakana name-entry keyboards |
| `Other_scene/result_prize/result_info_all.icg` | result_info_all, result_info_all2 | 順位 · 名前 · レベル · お金 · 株 · お店資産 · 総資産 · お店の数 · 株数 · 目標金額 · いただき回数 · ふりこみ回数 · そうがく · へいきん · 株もうけ · ターン数 (Latin: MAX) |
| `Other_scene/result_prize/result_main_bg.icg` | result_main_bg | 勝利ボーナス · 三賞ボーナス · 特別賞ボーナス · 目標金額ボーナス · 合計 · 所持コイン |
| `Other_scene/score/score_bg.icg` | score_bg_1_2s, score_bg_1_2u, score_bg_2_2_1u, score_bg_2_2_2u, score_bg_2_3u, score_bg_2_4_1u, score_bg_2_4_2u, score_bg_2_4_22u, score_bg_2_5_1u, score_bg_2_5_2u | 項目 · 値 · 回数 · 確率 · 順位 · 名前 · 位 · 回 · 勝ち点 · 総合順位 · 試合数 · 1位〜4位 · 位回数 · 破産 · 破産回数 · 破産させた回数 · だれが · だれに · だれから · いただき額 · ふりこみ額 · いただき回数 · ふりこみ回数 · 最大いただき額 · 最大ふりこみ額 · 最大お店価格 · 株もうけ額 · マップ名 · 価格 |
| `Other_scene/shoki_settei/shoki_main.icg` | shoki_main_1 | おとこ · おんな |
| `Other_scene/shoki_settei/shoki_sub.icg` | shoki_sub_1 | 名前 |
| `Other_scene/shop/shop_bg_01.icg` | shop_bg_01 | つけているアイテム · あたま · からだ · て · そのた · 持っている · 持っていない; also `0アバターパーツ名` |
| `Other_scene/t_save/t_save_bg_00.icg` | t_save_bg_01, t_save_bg_02 | 前回のデータ · プレイした日 · マップ名 · 目標金額 · あなたの総資産 · ターン数 · ターン目 · 対戦相手 |
| `Other_scene/title/title_bg_sub00.icg` | title_bg_sub00_1 (copyright screen) | キャラクターイラストレーション：天野シロ (the other lines are Latin) |
| `Other_scene/tour_mode/tour_bg_s.icg` | tour_bg_s01 | 対戦マップ · 難易度 |
| `Other_scene/ending/staff_roll_00.icg` | staff_roll_00_0 – _5 | staff roll: job titles and staff names, in kana |
| `Other_scene/ending/staff_roll_01.icg` | staff_roll_01_0 | staff roll (as above) |
| `Other_scene/ending/staff_roll_02.icg` | staff_roll_02_0 | staff roll (as above) |
| `Other_scene/ending/staff_roll_03.icg` | staff_roll_03_0 | staff roll (as above) |
| `Other_scene/ending/staff_roll_04.icg` | staff_roll_04_0 | staff roll (as above) |
| `Other_scene/ending/staff_roll_05.icg` | staff_roll_05_0 – _6 | staff roll (as above) |
| `casino/casino1/casi1_bg_s.icg` | casi1_bg_sd, casi1_bg_sm (slot pay table) | 株 (slot symbol) · 1枚 · 株5枚×Lv (Latin: 500G×Lv, WARP, DOKO DEMO) |
| `casino/casino1/casi1_bg_u.icg` | casi1_bg_u0_dq | いただき スロット, small kana on the sign above ITADAKI SLOT (kept as drawn: part of the logo, which reads ITADAKI SLOT under it) |
| `sys/bg/info_all.icg` | info_all_page1–3 | 順位 · 名前 · レベル · お金 · 株 · お店資産 · 総資産 · お店の数 · 株数 · 目標金額 · いただき回数 · ふりこみ回数 · そうがく · へいきん · 株もうけ · ターン数 · 位 (Latin: MAX) |
| `sys/bg/info_my.icg` | info_my_* | 位 · 名前 · 順位 · お金 · 株 · お店 · 総資産 · 増資% · エリア · レベル · 2位との差 · トップとの差 · もくひょう金額まで · 次の賞金 |
| `sys/bg/sys_m_bg.icg` | etc_kabuka_down, etc_kabuka_up, kabu_price, koukan_gap_l/_s, kyoubai_*, sell_price, start_chat, zoushi_amari | お店価格 · 買い物料 · 増資あまり · エリア · 株価 · 取引価格 · 差額 · 現在のお金 · 売り値 · 買い値 · 取引後のお金 · 分け前 · 配当 · 現在の入札価格 · あげる店 · もらう · あと · 秒 · お金 · 合計 · 売り出し価格 · 株価DOWN! (Latin: LEVEL UP!!, UP!!!) |
| `sys/bg/sys_s_bg.icg` | asset_state, asset_sisan* | 休 · リリーフ · チャットする (Latin: START) |
| `sys/chat_bg.icg` | chat_bg_* | チャット終了 · 送信 · 絵を消す (Latin: START) |

## Sprites (`.knce` / `.knch`)

| Directory | Files | Text |
|---|---|---|
| `Other_scene/avatar_select/` | `avaex_obj_00.knce` + `avaex_obj_00.knch` | 装着中 · はい · いいえ · アイテムを選択 · これで交換する |
| `Other_scene/avatar_trade/` | `v64_atrade_obj.knce` + `v64_atrade_obj.knch` | 交換中 · アイテム交換終了 · 参加してる人 · いたスト対戦 · アイテム交換 · 対戦待ち |
| `Other_scene/card_browse/` | `v64_card_main_obj.knce` + `v64_card_main_obj.knch` | ともだちの会員カード · ともだちコード入力 · あなたの会員カード · ともだちコードで登録 · 名前をかきなおす · コードをかきなおす · カードをすてる · やめる · コメント編集 · もどる · 決定 · キャンセル · はい · いいえ |
| `Other_scene/colle_other/` | `colle_other_obj.knce` + `colle_other_obj.knch` | キャラクターコレクション · チャンスカードコレクション · まえ · つぎ (Latin: BGM) |
| `Other_scene/colle_other/` | `colle_other_obj1.knce` | the track titles of the music list (all Japanese except `Hello, Happy Kingdom`) |
| `Other_scene/collection/` | `colle_obj_04_00.knce` + `colle_obj_04_00.knch` | はい · いいえ · ズーム · 回転 · はずす · きがえる · ズームイン · ズームアウト · タッチ! |
| `Other_scene/download/` | `v64_download_obj_u.knce` + `v64_download_obj_u.knch` | 対戦する · 通信をやめる |
| `Other_scene/ending/` | `v64_ED_rogo_s.knce` + `v64_ED_rogo_s.knch` | おめでとう! |
| `Other_scene/ending/` | `v64_ED_rogo_u.knce` + `v64_ED_rogo_u.knch` | 全ツアー制覇 |
| `Other_scene/free_char_select/` | `v128_fr_menu_u.knce` + `v128_fr_menu_u.knch` | はい · いいえ · 選びなおす |
| `Other_scene/free_char_select/` | `v64_fr_menu_u.knce` + `v64_fr_menu_u.knch` | はい · いいえ · 選びなおす |
| `Other_scene/free_char_select/` | `v128_fr_obj_u.knce` + `v128_fr_obj_u.knch` | 対戦相手選択 · マップ選択 · ランク · あと1人 · あと2人 · あと3人 · one kanji in a round stamp (cell 15, most likely 決: animation 16, shown on each opponent already chosen) |
| `Other_scene/free_char_select/` | `v64_fr_obj_u.knce` + `v64_fr_obj_u.knch` | as v128_fr_obj_u |
| `Other_scene/free_rule/` | `v64_rule_main_obj_1.knce` + `v64_rule_main_obj_1.knch` | ゲームを始める · 設定を変える |
| `Other_scene/free_rule/` | `v64_rule_main_obj_2.knce` + `v64_rule_main_obj_2.knch` | ルール設定 · 順番決定 · 目標金額 · 破産人数 · カジノ設定 · 取り引き設定 · 進行スピード · セリフ設定 · 空き地モード · ランダム · そのまま · オススメ · じぶんで · ひとり · ふたり · さんにん · ぜんぶ · スロットだけ · あり · なし · ふつう · はやい · 超はやい · すこし · かなり · この設定であそぶ · デフォルトに戻す |
| `Other_scene/free_rule/` | `v64_rule_main_obj_3.knce` + `v64_rule_main_obj_3.knch` | 目標金額を設定してください |
| `Other_scene/free_slot/` | `v64_jun_main_obj.knce` + `v64_jun_main_obj.knch` | 順番決めスロット |
| `Other_scene/free_slot/` | `v64_jun_sub_obj.knce` + `v64_jun_sub_obj.knch` | 数字 · 順番 · 大きい · 小さい · 1番 · 4番 |
| `Other_scene/lobby/` | `v64_lobby_obj_s0.knce` + `v64_lobby_obj_s0.knch` | グループを作る · 参加してる人 · Wi-Fi接続をする · やめる · はい · いいえ · ワイヤレス対戦 · ダウンロード対戦, and two four-line panels: いただきストリートDSの / DSカードを / もっている人どうしで / 対戦することができます。 and いただきストリートDSの / DSカードをもっていない / 人もいっしょに / 対戦することができます。 |
| `Other_scene/member_card/` | `v64_kaiin_obj.knce` + `v64_kaiin_obj.knch` | ともだちコード · 対戦成績 · つぎへ · あなたのともだちコード (Latin: COMPLETED!, Now Printing) |
| `Other_scene/name_input/` | `v64_name_main_obj.knce` + `v64_name_main_obj.knch` | 名前入力 · コメント編集 (titles) · 決定 · キャンセル (buttons; seen at name entry with `name_main_obj.icl`) |
| `Other_scene/park_main/` | `v128_p_obj_u.knce` + `v128_p_obj_u.knch` | the main menu and its sub-menus: メインメニュー · ツアーモード · フリープレイ · きせかえショップ · コレクション · 通信 · ルール説明 · セーブ/終了 and their items (買いにきた, あなたの会員カード, 基本ルール, 前回のつづき, …) · はい · いいえ · 下画面で状況を見られるよ! · 終了する |
| `Other_scene/park_main/` | `v128_p_obj_u_anm.knce` + `v128_p_obj_u_anm.knch` | the same menu labels, animated |
| `Other_scene/result_prize/` | `v128_result_award_obj.knce` + `v128_result_award_obj.knch` | いただき王 · 証券王 · 不動産王 · いただき賞 (1–17) |
| `Other_scene/result_prize/` | `v128_result_info_memu.knce` + `v128_result_info_memu.knch` | もどる · つぎへ · まえ |
| `Other_scene/result_prize/` | `v128_result_main_obj.knce` + `v128_result_main_obj.knch` | はい · いいえ · ゴールド · シルバー · ブロンズ · 特別賞発表 · 三賞発表 · 獲得コイン · 各賞一覧 · セーブしてつづける · セーブしておわる · セーブしない · 次へ進む · メニューに戻る · 対戦する · 通信をやめる (Latin: STAGE CLEAR!!, NOT CLEARED!) |
| `Other_scene/result_prize/` | `v128_result_sub_obj.knce` + `v128_result_sub_obj.knch` | 1位 · 2位 · 3位 · 4位 · 順位 · 名前 · 総資産 |
| `Other_scene/save_data/` | `v64_saved_obj.knce` + `v64_saved_obj.knch` | はい · いいえ · プレイヤーめいぼ · めいぼから消す |
| `Other_scene/score/` | `v128_score_obj.knce` + `v128_score_obj.knch` | 個人成績 · 成績一覧 · 賞一覧 · ベストテン · 総合順位 · マップごとの順位 · 破産回数 · 破産させ回数 · 最大いただき額 · 最大ふりこみ額 · いただき回数 · ふりこみ回数 · 最大お店価格 · 株もうけ額 · キャラ変更 |
| `Other_scene/score/` | `v128_score_info_memu.knce` + `v128_score_info_memu.knch` | まえ · つぎ |
| `Other_scene/shoki_settei/` | `v64_shoki_obj.knce` + `v64_shoki_obj.knch` | 性別選択 · 顔選択 · アイテム選択 · 最終確認 · こんな感じ? · はい · いいえ |
| `Other_scene/shop/` | `shop_obj_00.knce` + `shop_obj_00.knch` | きせかえショップ · 買いにきた · 売りにきた · きがえる · メニューに戻る |
| `Other_scene/shop/` | `shop_obj_00_anm.knce` + `shop_obj_00_anm.knch` | 買いにきた · 売りにきた · きがえる · メニューに戻る |
| `Other_scene/shop/` | `shop_obj_01.knce` + `shop_obj_01.knch` | 装備中 · 何を買いますか? · 何を売りますか? · 何にきがえますか? · はい · いいえ · 買う · 売る · きがえる · はずす · コイン · 枚 · 回転 |
| `Other_scene/title/` | `v128_title_obj_00.knce` + `v128_title_obj_00.knch` | いただきストリート (the title logo; Latin: DS, DRAGON QUEST, SUPER MARIO) |
| `Other_scene/tour_mode/` | `v128_tour_font.knce` + `v128_tour_font.knch` | tour names: トロデーンで 遊んでーん ツアー · ヨッシーのワクワク おさんぽ ツアー · どきどき! ホラーアドベンチャーツアー · にいさんとの思い出 キノコ王国一周 ツアー · 美人だらけの いたスト ツアー · 大天才!ワリオ様の パワフルいただき ツアー · メロメロ! (animation frames) |
| `Other_scene/tour_mode/` | `v128_tour_font2.knce` + `v128_tour_font2.knch` | tour names: いっしょに たんけん! · ふたたび ぼうけんへ! 伝説のヒーローツアー · いざ伝説の地へ… · ロトの勇者たいけんツアー · 決戦クッパ城! いたスト王座決定戦 · お宝はっくつツアー (animation frames; also cells of ? marks) |
| `Other_scene/tour_mode/` | `v128_tour_obj_u0.knce` + `v128_tour_obj_u0.knch` | はい · いいえ · ツアー選択 · 参加者 (Latin: CLEAR!) |
| `casino/` | `v64_casi_logo.knce` + `v64_casi_logo.knch` | いただきスロット |
| `casino/` | `v64_casi_logo2.knce` + `v64_casi_logo2.knch` | あみだ ドカン |
| `casino/` | `v64_casi_logo3.knce` + `v64_casi_logo3.knch` | モンスターコロシアム |
| `casino/` | `v64_casi_logo4.knce` + `v64_casi_logo4.knch` | 銀の タロット |
| `casino/casino1/` | `v64_casi1_obj_0.knce` + `v64_casi1_obj_0.knch` | 株 (slot symbol) |
| `casino/casino4/` | `trans_casi4_obj_c00.knce` | 魔術師 |
| `casino/casino4/` | `trans_casi4_obj_c01.knce` | 皇帝 |
| `casino/casino4/` | `trans_casi4_obj_c02.knce` | 恋人 |
| `casino/casino4/` | `trans_casi4_obj_c03.knce` | 戦車 |
| `casino/casino4/` | `trans_casi4_obj_c04.knce` | 力 |
| `casino/casino4/` | `trans_casi4_obj_c05.knce` | 運命の輪 |
| `casino/casino4/` | `trans_casi4_obj_c06.knce` | 吊るし人 |
| `casino/casino4/` | `trans_casi4_obj_c07.knce` | 死神 |
| `casino/casino4/` | `trans_casi4_obj_c08.knce` | 星 |
| `casino/casino4/` | `trans_casi4_obj_c09.knce` | 月 |
| `casino/casino4/` | `trans_casi4_obj_c10.knce` | 太陽 |
| `casino/casino4/` | `trans_casi4_obj_c11.knce` | 審判 |
| `casino/casino4/` | `trans_casi4_obj_c12.knce` | 世界 |
| `casino/casino4/` | `v64_casi4_obj_u0.knce` + `v64_casi4_obj_u0.knch` | 下画面で · カードを選んでね · どうなる · だれ, and the single kana だ れ が ど う な る |
| `sys/` | `chat_open.knce` + `chat_open.knch` | チャットする (Latin: START) |
| `sys/obj/` | `trans_help.knce` | the 15 command help bubbles: 株情報を確認します · ダイスをふります · ぎんこうに株を売ります · マップを見ます · 自分のお店を競売に出します · 自分のお店を他人に売ります · 他人のお店を買います · 他人とお店を交換します · 空き地のお店を改築します · 自分の状況を確認します · 全体の状況を確認します · 優勝の条件を確認します · 各種設定を変更します · リリーフに代わります · ゲームをセーブして中断します |
| `sys/obj/` | `trans_info_memu.knce` | もどる · つぎへ |
| `sys/obj/` | `trans_menu_2.knce` | はい · いいえ · 条件を変更 · 1軒 · 2軒 · 交渉 · 差額を調整 · 株情報 · 中止 · もどる · お金をもらう · お金を払う · 差額を0に · 株を売る · お店を売る · ストップ · おまかせ · ふつう · はやい · 超はやい · 表示する · 表示しない · 決定 · キャンセル |
| `sys/obj/` | `trans_short_cut.knce` | マップ · メニュー · 株をもっている エリアへ移動 · 9まい · 10まい · 表示切替 · 対象のマスへ移動 · 金額を入力 · 倍りつ↑ · 倍りつ↓ · 説明を表示 · リストを表示 (Latin: MAX, +100G, +10G) |
| `sys/obj/` | `trans_winner.knce` | 破産 |
| `sys/obj/` | `v64_20x24.knce` + `v64_20x24.knch` | 終了! (Latin: PAUSE, digits) |
| `sys/obj/` | `v64_icon.knce` + `v64_icon.knch` | このお店は 5倍買いできます!! |
| `sys/obj/` | `v64_menu_1.knce` + `v64_menu_1.knch` | ダイス · かぶ · マップ · おみせ · データ · そのた · つうしん · 競売に出す · お店を売る · お店を買う · お店を交換 · 空き地改築 · 自分の状況 · 全体の状況 · 目標の確認 · オプション · リリーフ · 中断セーブ |
| `sys/obj/` | `v64_smap.knce` + `v64_smap.knch` | 休 (one 8-pixel icon) |
| `sys/wifi_icon/` | `v128_wifi_wait.knce` + `v128_wifi_wait.knch` | 選択中… |
| `sys/wifi_icon/` | `v64_wifi_wait.knce` + `v64_wifi_wait.knch` | 選択中… |
| `sys/wifi_icon/` | `wifi_casino.knce` | あと · 秒 |

Redrawn so far (sprites): every text cell of both `park_main` sprite sets (the labels, the
panel titles, はい · いいえ · 終了する · メニューに戻る and the balloon
下画面で状況を見られるよ!), and the board's command menu (`sys/obj/v64_menu_1`:
the icons' names and the submenu rows) buttons (`sys/obj/trans_menu_2`), key hints (`trans_short_cut`), page arrows
(`trans_info_memu`), help bubbles (`trans_help`), 終了! (`v64_20x24`), 破産 (`trans_winner`), the
buyout notice (`v64_icon`), 休 on the mini-map (`v64_smap`) and the slot reels' stock mark
(`casino/casino1/v64_casi1_obj_0`, as on the pay table); and, in `Other_scene`, item
exchange (`avatar_select/avaex_obj_00`), the trade lobby (`avatar_trade/v64_atrade_obj`), the
friends' cards (`card_browse/v64_card_main_obj`), the title logo (`title/v128_title_obj_00`, FORTUNE STREET), the collection (`colle_other/colle_other_obj`, the music list's titles `colle_other_obj1`,
`collection/colle_obj_04_00`), download play (`download/v64_download_obj_u`), the opponent and
board choice (`free_char_select/v128_fr_obj_u`, `v64_fr_obj_u`, `v128_fr_menu_u`,
`v64_fr_menu_u`), the rule screen's buttons, settings and target prompt (`free_rule/v64_rule_main_obj_1`,
`_2`, `_3`), the turn-order slot's signs (`free_slot/v64_jun_sub_obj`), the link lobby
(`lobby/v64_lobby_obj_s0`), the member card (`member_card/v64_kaiin_obj`), the results'
buttons, standings and prize screen (`result_prize/v128_result_info_memu`,
`v128_result_sub_obj`, `v128_result_main_obj`, `v128_result_award_obj`), the save screen's member list
(`save_data/v64_saved_obj`), the record pages (`score/v128_score_obj`, `v128_score_info_memu`)
first-time setup (`shoki_settei/v64_shoki_obj`), name entry (`name_input/v64_name_main_obj`) and the dress-up shop (`shop/shop_obj_01`;
`shop_obj_00` and `shop_obj_00_anm` are never loaded, see `english/PROCESS.md`), tour select
(`tour_mode/v128_tour_obj_u0`), the tour names (`v128_tour_font`, `v128_tour_font2`), the
turn-order slot's title (`free_slot/v64_jun_main_obj`), the ending's titles (`ending/v64_ED_rogo_s`,
`v64_ED_rogo_u`) the casino games' titles (`casino/v64_casi_logo` to `v64_casi_logo4`), the Silver Tarot's cards and
top screen (`casino/casino4/trans_casi4_obj_c00` to `c12`, `v64_casi4_obj_u0`), the chat button
(`sys/chat_open`) and the link-play signs (`sys/wifi_icon/v128_wifi_wait`, `v64_wifi_wait`, `wifi_casino`), by `english/tools/labels.py` from
`labels.cfg`.

Redrawn so far (BG tile sets): every word of `sys/bg/sys_m_bg.icg` (the
board's stock, trade and auction panels and the 株価 UP!!! / DOWN! banners),
`sys/bg/info_all.icg` (the standings pages), `Other_scene/result_prize/result_info_all.icg`
(the same pages on the results screen), `Other_scene/result_prize/result_main_bg.icg`
(the bonus tally), `sys/bg/sys_s_bg.icg` (休 and the
unused chat button; the リリーフ labels are named by no map and stay),
`sys/chat_bg.icg` (the chat screen's buttons), `Other_scene/tour_mode/tour_bg_s.icg`
(Board, Difficulty), `Other_scene/member_card/kaiin_bg.icg` (the member card), `Other_scene/shoki_settei/shoki_main.icg`
and `shoki_sub.icg` (Boy, Girl and Name at first-time setup), `Other_scene/name_input/name_bg.icg` (Name) and `name_main_bg.icg` (the
keyboards' tabs; the kana keys stay, as they are what the player types), `Other_scene/free_char_select/fr_bg.icg` (Profile), `Other_scene/colle_other/colle_other_bg.icg` (the collection's
Profile, Name, Face, Left and Title), `Other_scene/avatar_select/avaex_bg_00.icg` and
`avaex_bg_01.icg` (item exchange), `Other_scene/avatar_trade/atrade_bg_s.icg` and `atrade_bg_u.icg` (the trade
lobby), `Other_scene/collection/colle_bg_04_01.icg` (the item collection), `Other_scene/shop/shop_bg_01.icg` (the shop), `Other_scene/lobby/lobby_bg_u.icg` (the lobby's banner and the connection error screen), `Other_scene/title/title_bg_sub00.icg` (the illustrator's credit), `casino/casino1/casi1_bg_s.icg` (the slot's pay table), `Other_scene/score/score_bg.icg` (the record screens), `Other_scene/ending/staff_roll_00.icg` – `staff_roll_05.icg` (the staff roll, romanised from its kana), `Other_scene/t_save/t_save_bg_00.icg` (the last game's
summary) and `sys/bg/info_my.icg` (the
status panels),
by `english/tools/bglabels.py` from `bglabels.cfg`. `start_chat` is never
loaded by the game.

## 3D textures

| File | Text |
|---|---|
| `sys/relief_1a.nsbmd – relief_1d.nsbmd` | リリーフ中 |
| `sys/relief_2a.nsbmd – relief_2d.nsbmd` | SELECTボタンで　リリーフを　かいじょできます。 |
| `sys/relief_3a.nsbmd – relief_3d.nsbmd` | リリーフを かいじょしました。次ターンから 操作できます。 |
| `sys/relief_4a.nsbmd – relief_4d.nsbmd` | 現在 リリーフ中です。 |
| `sys/relief_5a.nsbmd – relief_5d.nsbmd` | 回線切断のため リリーフがプレイ中です。 |
| `Other_scene/park_main/park_07.nsbmd, texture p_07_29keiji` | つうしんロビー (Latin: WELCOME) |
| `masu/masu.tximg (board squares)` | 100G 均一 · 休 (twice: on a sign, and under a bed) (Latin: BANK, SALE, 30% UP, 50% OFF, ×2, CASINO) |

The five `relief_*` sets are four colour versions (a–d) of the same banner.

Redrawn (all of them), by `english/tools/textures.py` from `textures.cfg`:
the COM banners (`relief_1`: COM; `relief_2` to `_5`: Press SELECT to end
COM control. · COM control ended. You play next turn. · Now under COM
control. · Disconnected, so the COM is playing.), the link lobby's sign (Link
Lobby over WELCOME) and the board squares (FLAT under 100G, the SHUT badge,
REST on the sign under the bed).

## Checked: Latin text only

No Japanese, listed so they are not checked again. Translating them is optional.

* Backgrounds: `title/title_bg_main00` (company logos), `casino/casino1/casi1_bg_u`
  (SUPER ITADAKI SLOT; the Dragon Quest sign also has the kana above),
  `casino/casino2/casi2_bg_s` (A–Z, digits) and its `casi2_bg_u1` map
  (WELCOME TO WARP ZONE !), `sys/bg/sys_slot` (AREA SLOT, STOP),
  `sys/bg/chance` and `colle_other_bg_4` (CARD No.).
* Sprites: `title/v128_title_obj_01` (PUSH START), `sys/obj/trans_mise_icon`,
  `trans_mise_normal` and `v64_mise_icon` (SALE), `tour_mode/v64_tour_obj_s0`
  (CLEAR!), `casino/casino3/v64_casi3_obj_0` (TIME UP!), the score trophies
  `score/v128_score_tro_big_*` (engraved numbers and letters),
  `free_char_select/v128_fr_map_m01` (map logo).
* 3D textures: avatar outfits (a jersey with MARIO 1), board textures
  (MARIO STADIUM, a baseball scoreboard, banners along a race track), the trophy
  models (1000G, ITADAKI), a stock certificate (STOCK).
* Chance cards: CHANCE, WORLD 3-3, WORLD 4-4, 1UP, MARIO ×05.

## Not graphics, but also Japanese

The ROM banner (`banner.bin`) has the same title in all six language slots:
`いただきストリートDS` / `SQUARE ENIX` (now written by `english/tools/banner.py`).
