# Phrases for the board

[Learn Japanese](README.md) · Back: [Grammar](grammar.md) · Next: [The Venture cards](cards.md)

A whole match, in the order things happen. These are the messages you see again and again, which is the best way to learn anything.

## Your turn

| Japanese | How to read it | English | Message |
|---|---|---|---|
| ○○さんの順番です。 | ○○ san no junban desu. | It's ○○'s turn. | GameSysMsg 2 |
| ここに止まりますか？ | Koko ni tomarimasu ka? | Stop here? | GameSysMsg 4 |
| もう一度ダイスをふることができます。 | Mou ichido daisu o furu koto ga dekimasu. | You can roll the die again. | GameSysMsg 25 |
| このマスは選べません。 | Kono masu wa erabemasen. | You can't choose this square. | GameSysMsg 108 |
| 優勝目前！　ぎんこうへ急げ！ | Yuushou mokuzen! Ginkou e isoge! | Victory is near! Hurry to the bank! | GameSysMsg 3 |

順番 *junban* is your place in a queue. 番 *ban* alone is a turn.

## Landing on a shop

| Japanese | How to read it | English | Message |
|---|---|---|---|
| このお店を　○Ｇで買いますか？ | Kono omise o ○ G de kaimasu ka? | Buy this shop for ○G? | GameSysMsg 12 |
| このお店を5倍の値段の　○Ｇで買いますか？ | Kono omise o gobai no nedan no ○ G de kaimasu ka? | Buy out this shop for five times its value, ○G? | GameSysMsg 11 |
| 自分のお店に止まったので増資ができます。　増資しますか？ | Jibun no omise ni tomatta no de zoushi ga dekimasu. Zoushi shimasu ka? | You landed on your own shop, so you can invest. Will you invest? | GameSysMsg 5 |
| 増資するお店を選んでください。 | Zoushi suru omise o erande kudasai. | Choose a shop to invest in. | GameSysMsg 9 |
| ○Ｇまで増資できます。　いくら増資しますか？ | ○ G made zoushi dekimasu. Ikura zoushi shimasu ka? | You can invest up to ○G. How much will you invest? | GameSysMsg 10 |
| すべてのお店はMAXまで増資されています。 | Subete no omise wa MAX made zoushi sarete imasu. | All your shops are at max capital. | GameSysMsg 7 |

よろしいですか *yoroshii desu ka* is a very polite "is that all right?". The game asks it before anything you might regret:

| Japanese | How to read it | English | Message |
|---|---|---|---|
| ここを買うとお店を売ることに　なります。　よろしいですか？ | Koko o kau to omise o uru koto ni narimasu. Yoroshii desu ka? | Buying this means selling one of your shops. Is that OK? | GameSysMsg 13 |
| ○○を建てます。　よろしいですか？ | ○○ o tatemasu. Yoroshii desu ka? | Build the ○○. Is that OK? | GameSysMsg 27 |
| このお店を売ります。　よろしいですか？ | Kono omise o urimasu. Yoroshii desu ka? | Sell this shop. OK? | chanceEventMsg 28 |
| ○○を○○に改築します。　よろしいですか？ | ○○ o ○○ ni kaichiku shimasu. Yoroshii desu ka? | The ○○ becomes the ○○. Is that OK? | GameSysMsg 100 |

## No money, no luck

| Japanese | How to read it | English | Message |
|---|---|---|---|
| お金が足りません。 | Okane ga tarimasen. | Not enough gold. | GameSysMsg 48 |
| お金が足りません。　株やお店を売ってください。 | Okane ga tarimasen. Kabu ya omise o utte kudasai. | Not enough gold. Sell stocks or shops. | GameSysMsg 49 |
| お金と株がないので増資できません。 | Okane to kabu ga nai no de zoushi dekimasen. | You have no gold or stocks to invest. | GameSysMsg 6 |
| このお店を買うには　資産が足りません。 | Kono omise o kau ni wa shisan ga tarimasen. | Not enough assets to buy this shop. | GameSysMsg 46 |
| 残念！　増資するお金を　持っていませんでした。 | Zannen! Zoushi suru okane o motte imasendeshita. | Too bad! You don't have the gold to invest. | chanceEventMsg 20 |
| 買えるお店はありませんでした。 | Kaeru omise wa arimasendeshita. | There were no shops you could buy. | GameSysMsg 45 |

足りる *tariru* is "to be enough", so 足りません is "it is not enough". It is the most painful word in the game.

## Stocks

| Japanese | How to read it | English | Message |
|---|---|---|---|
| ぎんこうで株が買えます。　株を買いますか？ | Ginkou de kabu ga kaemasu. Kabu o kaimasu ka? | You can buy stocks at the bank. Will you buy stocks? | GameSysMsg 17 |
| 株屋で株が買えます。　株を買いますか？ | Kabuya de kabu ga kaemasu. Kabu o kaimasu ka? | You can buy stocks at the stockbroker. Will you buy stocks? | GameSysMsg 24 |
| 株を買うエリアを選んでください。 | Kabu o kau eria o erande kudasai. | Pick a district to buy in. | GameSysMsg 19 |
| ○枚まで買えます。　何枚買いますか？ | ○ mai made kaemasu. Nanmai kaimasu ka? | You can buy up to ○. How many? | GameSysMsg 20 |
| 株を売るエリアを選んでください。 | Kabu o uru eria o erande kudasai. | Pick a district to sell in. | GameSysMsg 54 |
| ○枚まで売れます。　何枚売りますか？ | ○ mai made uremasu. Nanmai urimasu ka? | You can sell up to ○. How many? | GameSysMsg 55 |
| 移動中は株を売れません。 | Idouchuu wa kabu o uremasen. | No selling while moving. | GameSysMsg 56 |

## Building on a vacant plot

| Japanese | How to read it | English | Message |
|---|---|---|---|
| どのお店を建てますか？ | Dono omise o tatemasu ka? | What will you build? | GameSysMsg 26 |
| 何も建てません。 | Nani mo tatemasen. | Build nothing. | GameSysMsg 28 |
| 改築する空き地を選んでください。 | Kaichiku suru akichi o erande kudasai. | Choose a vacant plot to renovate. | GameSysMsg 98 |
| どのお店に改築しますか？ | Dono omise ni kaichiku shimasu ka? | What will you renovate it into? | GameSysMsg 99 |
| サーカス小屋を100Ｇで　大きくしますか？ | Saakasu koya o hyaku G de ookiku shimasu ka? | Expand your circus for 100G? | GameSysMsg 31 |
| 気球にのって　ここに移動しますか？ | Kikyuu ni notte koko ni idou shimasu ka? | Fly here by balloon? | GameSysMsg 36 |

## Trades and auctions

| Japanese | How to read it | English | Message |
|---|---|---|---|
| 売りたい自分のお店を　選んでください。 | Uritai jibun no omise o erande kudasai. | Choose one of your shops to sell. | GameSysMsg 65 |
| このお店をだれに売りますか？　左右で選んでください。 | Kono omise o dare ni urimasu ka? Sayuu de erande kudasai. | Who will you sell this shop to? Choose with left and right. | GameSysMsg 66 |
| このお店をいくらで売りますか？ | Kono omise o ikura de urimasu ka? | How much will you sell it for? | GameSysMsg 67 |
| ○○さん　このお店を買いますか？ | ○○ san kono omise o kaimasu ka? | ○○, will you buy this shop? | GameSysMsg 69 |
| このお店をいくらで買いますか？ | Kono omise o ikura de kaimasu ka? | How much will you offer? | GameSysMsg 75 |
| 自分のお店は2軒まとめて交換　できます。　何軒交換しますか？ | Jibun no omise wa niken matomete koukan dekimasu. Nangen koukan shimasu ka? | You can trade up to two of your shops at once. How many will you trade? | GameSysMsg 79 |
| 相手からもらう金額を入力してください。 | Aite kara morau kingaku o nyuuryoku shite kudasai. | Enter the gold you'll receive. | GameSysMsg 90 |
| 相手に支払う金額を入力してください。 | Aite ni shiharau kingaku o nyuuryoku shite kudasai. | Enter the gold you'll pay. | GameSysMsg 91 |
| Japanese | How to read it | English | Message |
|---|---|---|---|
| 競売に出したい　自分のお店を　選んでください。 | Kyoubai ni dashitai jibun no omise o erande kudasai. | Choose one of your shops to auction. | GameSysMsg 57 |
| このお店を競売にかけますか？ | Kono omise o kyoubai ni kakemasu ka? | Put this shop up for auction? | GameSysMsg 58 |
| 競売をはじめます。 | Kyoubai o hajimemasu. | Let the auction begin! | GameSysMsg 59 |
| 入札できる上限は○Ｇです。 | Nyuusatsu dekiru jougen wa ○ G desu. | You can bid up to ○G. | GameSysMsg 61 |
| 現在の入札金額より高い金額を入力してください。 | Genzai no nyuusatsu kingaku yori takai kingaku o nyuuryoku shite kudasai. | Enter more than the current bid. | GameSysMsg 62 |
| そこまで！　○○さんが落札しました。 | Soko made! ○○ san ga rakusatsu shimashita. | Sold! ○○ wins the auction! | GameSysMsg 63 |
| ぎんこうが買い取りました。 | Ginkou ga kaitorimashita. | The bank bought it. | GameSysMsg 64 |

落札 *rakusatsu* is winning an auction. It is written with 落, "fall", and 札, a tag or a bid. 入札 *nyuusatsu*, making a bid, puts the tag in: 入 is "enter".

## Good news

| Japanese | How to read it | English | Message |
|---|---|---|---|
| レベルアップ！　ぎんこうから賞金がもらえます。 | Reberuappu! Ginkou kara shoukin ga moraemasu. | Promotion! The bank pays you your salary. | GameSysMsg 21 |
| ラッキー！　他人の分け前がもらえます。 | Rakkii! Tanin no wakemae ga moraemasu. | Lucky! You get a commission on others' fees. | GameSysMsg 22 |
| チャンスカードスペシャル！　○Ｇのボーナス！ | Chansu kaadosupesharu! ○ G no boonasu! | Venture card special! A ○G bonus! | GameSysMsg 16 |
| 神の御加護！特別収入！　○Ｇもらえる！ | Kami no gokago! Tokubetsu shuunyuu! ○ G moraeru! | Divine blessing! Special income! You get ○G! | GameSysMsg 39 |
| 自分のさかばに止まったので　みんなでパーティー！全員集合！ | Jibun no sakaba ni tomatta no de minna de paatii! Zen'in shuugou! | You landed on your own bar! Party time! Everyone gather round! | GameSysMsg 41 |
| ○○さん　○○エリアを　独占しました！ | ○○ san ○○ eria o dokusen shimashita! | ○○ dominates the ○○ district! | GameSysMsg 158 |

おめでとう, congratulations, is what you say to somebody else. For yourself, there is やった.

## What the squares do

Every one of these is the same sentence: 止まると…, "when you stop here…". Read them in a row and the pattern will never leave you.

| Japanese | How to read it | English | Message |
|---|---|---|---|
| 止まると　チャンスカードが　引けます。 | Tomaru to chansu kaado ga hikemasu. | Land here to draw a venture card. | GameSysMsg 146 |
| 止まると　株が買えます。 | Tomaru to kabu ga kaemasu. | Land here to buy stocks. | GameSysMsg 147 |
| 止まると　別の場所へ　ワープします。 | Tomaru to betsu no basho e waapu shimasu. | Land here to warp somewhere else. | GameSysMsg 148 |
| 止まると　カジノゲームで　あそべます。 | Tomaru to kajino geemu de asobemasu. | Land here to play arcade games. | GameSysMsg 150 |
| スイッチをふむと　なにかが　おこります。 | Suitchi o fumu to nani ka ga okorimasu. | Step on the switch and something happens. | GameSysMsg 151 |
| 止まると　マップが4つに　分かれます。 | Tomaru to mappu ga yottsu ni wakaremasu. | Land here to split the board into four parts. | GameSysMsg 152 |
| 止まると　別の場所へ　移動します。 | Tomaru to betsu no basho e idou shimasu. | Land here to move somewhere else. | GameSysMsg 153 |
| 止まると　ほかの人の場所に　飛んでいけます。 | Tomaru to hoka no hito no basho ni tonde ikemasu. | Land here to fly to another player. | GameSysMsg 154 |
| 入ると　別の場所に　移動します。 | Hairu to betsu no basho ni idou shimasu. | Go in here to come out somewhere else. | GameSysMsg 155 |
| 止まると　1ターンのあいだ　すごい分け前が　もらえます。 | Tomaru to ichi taan no aida sugoi wakemae ga moraemasu. | Land here to earn a huge commission for one turn. | GameSysMsg 157 |
| 止まると　分かれている　マップがもとに　もどります。 | Tomaru to wakarete iru mappu ga moto ni modorimasu. | Land here to put the board back together. | GameSysMsg 160 |

## The end

| Japanese | How to read it | English | Message |
|---|---|---|---|
| 1人　破産すると　ゲーム終了です。 | Hitori hasan suru to geemu shuuryou desu. | Ends when 1 player goes bankrupt. | ThemeParkSysMsg 47 |
| ほかの人を　破産させて　優勝する。 | Hoka no hito o hasan sasete yuushou suru. | Win by bankrupting someone. | ThemeParkSysMsg 95 |
| すべてのお店を　自分のものにして　優勝する。 | Subete no omise o jibun no mono ni shite yuushou suru. | Win by owning every shop. | ThemeParkSysMsg 96 |
| 自分のお店に　たくさん　止まってもらう。 | Jibun no omise ni takusan tomatte morau. | Have others stop at your shops a lot. | ThemeParkSysMsg 92 |

優勝 *yuushou* is winning a whole competition. 破産 *hasan* is the other way a match can end.

## The arcade

| Japanese | How to read it | English | Message |
|---|---|---|---|
| いただきスロットへ　ようこそ！ | Itadaki surotto e youkoso! | Welcome to the Itadaki Slot! | casinoMsg 0 |
| 説明を　聞きますか？ | Setsumei o kikimasu ka? | Want to hear how to play? | casinoMsg 1 |
| 同じ絵を　そろえると　大当たり！ | Onaji e o soroeru to ooatari! | to hit the jackpot! | casinoMsg 3 |
| 株マークが　そろうと　いちばん高い株を　5枚もらえます！ | Kabu maaku ga sorou to ichiban takai kabu o gomai moraemasu! | Line up stock marks to get 5 shares of the top stock! | casinoMsg 8 |
| どこでも　好きな場所へ　ワープすることが　できます！ | Doko demo suki na basho e waapu suru koto ga dekimasu! | to warp to any square you like! | casinoMsg 11 |
| 賞金　500Ｇが　もらえます！ | Shoukin gohyaku G ga moraemasu! | you win a prize of 500G! | casinoMsg 13 |
| ○○さん　ドカンを選んでください。 | ○○ san dokan o erande kudasai. | ○○, choose a pipe. | casinoMsg 60 |
| 残念！はずれです。　また　遊んでね。 | Zannen! Hazure desu. Mata asonde ne. | Too bad! No win. Come play again. | casinoMsg 18 |

## The Monster Colosseum: Dragon Quest grammar

The colosseum talks like an old Dragon Quest game. Hardly a kanji in sight, wide gaps between the words, and nearly always the same few sentences. It is about the easiest real Japanese you will find. ○ is a monster, a spell or a number.

| Japanese | How to read it | English | Message |
|---|---|---|---|
| ○○が　あらわれた！ | ○○ ga arawareta! | ○○ appears! | casinoMsg 76 |
| ○○の　こうげき！ | ○○ no kougeki! | ○○ attacks! | casinoMsg 80 |
| ○○の　こうげき！　○○に　○のダメージ！ | ○○ no kougeki! ○○ ni ○ no dameeji! | ○○ attacks! ○○ takes ○ damage! | casinoMsg 81 |
| ○○の　こうげき！　○○に　○のダメージ！　○○を　たおした！ | ○○ no kougeki! ○○ ni ○ no dameeji! ○○ o taoshita! | ○○ attacks! ○○ takes ○ damage! ○○ is defeated! | casinoMsg 82 |
| ○○の　こうげき！　つうこんの　いちげき！　○○に　○のダメージ！ | ○○ no kougeki! Tsuukon no ichigeki! ○○ ni ○ no dameeji! | ○○ attacks! A terrific blow! ○○ takes ○ damage! | casinoMsg 84 |
| ○○の　こうげき！　ミス！　○○は　ダメージをうけない！ | ○○ no kougeki! Misu! ○○ wa dameeji o ukenai! | ○○ attacks! Miss! ○○ takes no damage! | casinoMsg 86 |
| ○○は　○○を　となえた！ | ○○ wa ○○ o tonaeta! | ○○ casts ○○! | casinoMsg 87 |
| ○○は　○○を　となえた！　○○には　じゅもんが　きかなかった！ | ○○ wa ○○ o tonaeta! ○○ ni wa jumon ga kikanakatta! | ○○ casts ○○! ○○ is unaffected by the spell! | casinoMsg 90 |
| ○○は　○○を　となえた！　○○の　きずが　かいふくした！ | ○○ wa ○○ o tonaeta! ○○ no kizu ga kaifuku shita! | ○○ casts ○○! ○○'s wounds are healed! | casinoMsg 91 |
| ○○は　ほのおをはいた！　○○に　○のダメージ！ | ○○ wa honoo o haita! ○○ ni ○ no dameeji! | ○○ breathes fire! ○○ takes ○ damage! | casinoMsg 93 |
| ○○は　ふぶきをはいた！　○○に　○のダメージ！ | ○○ wa fubuki o haita! ○○ ni ○ no dameeji! | ○○ breathes a blizzard! ○○ takes ○ damage! | casinoMsg 96 |
| ○○は　あまいいきを　はいた！　○○を　ねむらせた！ | ○○ wa amai iki o haita! ○○ o nemuraseta! | ○○ breathes sweet breath! ○○ falls asleep! | casinoMsg 99 |
| ○○は　ねむっている。 | ○○ wa nemutte iru. | ○○ is asleep. | casinoMsg 101 |
| ○○は　めをさました！ | ○○ wa me o samashita! | ○○ wakes up! | casinoMsg 102 |

| Japanese | Kana | Say it | Meaning |
|---|---|---|---|
| あらわれる |  | arawareru | to appear |
| こうげき |  | kougeki | attack |
| たおす |  | taosu | to defeat |
| となえる |  | tonaeru | to chant, to cast a spell |
| じゅもん |  | jumon | spell |
| ほのお |  | honoo | flame |
| ふぶき |  | fubuki | blizzard |
| ねむる |  | nemuru | to sleep |
| きず |  | kizu | wound |

The monsters who fight there:

| Japanese | Say it | English |
|---|---|---|
| キャタピラー | Kyatapiraa | Killerpillar |
| さまようよろい | Samayou yoroi | Restless armour |
| おばけきのこ | Obake kinoko | Funghoul |
| ギズモ | Gizumo | Cumaulus |
| キメラ | Kimera | Chimaera |
| ゴーレム | Gooremu | Golem |
| しりょうのきし | Shiryou no kishi | Skeleton soldier |
| はぐれメタル | Hagure metaru | Liquid metal slime |
| ドラゴン | Doragon | Green dragon |
| サラマンダー | Saramandaa | Infernal serpent |
| やまたのおろち | Yamata no Orochi | Orochi |
| ドラゴンゾンビ | Doragon zonbi | Dragon zombie |

さまようよろい is "wandering armour", おばけきのこ is "ghost mushroom", and しりょうのきし is "knight of the dead". Yamata no Orochi is the eight-headed serpent of Japanese myth.

## The Silver Tarot: Japanese in a long robe

The fortune-teller speaks slowly, formally, and in riddles. This is the hardest Japanese in the game. The card names are worth having, because they are the usual Japanese names of the tarot cards:

| Card | Say it | English |
|---|---|---|
| 皇帝 | koutei | The Emperor |
| 運命の輪 | unmei no wa | The Wheel of Fortune |
| 吊るし人 | tsurushibito | The Hanged Man |
| 世界 | sekai | The World |
| 審判 | shinpan | Judgement |
| 魔術師 | majutsushi | The Magician |
| 恋人 | koibito | The Lovers |
| 戦車 | sensha | The Chariot |
| 力 | chikara | Strength |
| 死神 | shinigami | Death |
| 星 | hoshi | The Star |
| 月 | tsuki | The Moon |
| 太陽 | taiyou | The Sun |

| Japanese | How to read it | English | Message |
|---|---|---|---|
| 銀のタロットへ　ようこそ……。 | Gin no tarotto e youkoso... | Welcome to the Silver Tarot... | casinoMsg 115 |
| ごらんなさい……。　カードが　よげんを　ささやきました……。 | Goran nasai... Kaado ga yogen o sasayakimashita... | Behold... The cards have whispered a prophecy... | casinoMsg 128 |
| タロットカードは　しんじつをうつす　かがみ……。　道にまよったら　またおこしなさい……。 | Tarotto kaado wa shinjitsu o utsusu kagami... Michi ni mayottara mata okoshi nasai... | The tarot is a mirror of truth... If you lose your way, come again... | casinoMsg 129 |
| ［皇帝］のカード……　地位と　めいよを　むさぼる支配者。 | [Koutei] no kaado... Chii to meiyo o musaboru shihaisha. | The Emperor... 　A ruler hungry for rank and glory. | casinoMsg 132 |
| ［運命の輪］のカード……　運命に導かれて　ここへ　おとずれた者。 | [Unmei no wa] no kaado... Unmei ni michibikarete koko e otozureta mono. | The Wheel of Fortune... 　One led here by fate. | casinoMsg 134 |
| ［審判］のカード……　神の　審判に　選ばれし者。 | [Shinpan] no kaado... Kami no shinpan ni erabareshi mono. | Judgement... 　One chosen by the gods' judgement. | casinoMsg 140 |
| ［死神］のカード……こ　これは……　死を招く者の　気配！ | [Shinigami] no kaado... Ko kore wa... Shi o maneku mono no kehai! | Death... Wh-what is this... 　The sign of one who brings death! | casinoMsg 154 |
| ［星］のカード……　天から　ふり注ぐ　幸運の星。 | [Hoshi] no kaado... Ten kara furisosogu kouun no hoshi. | The Star... 　Stars of luck from the heavens. | casinoMsg 156 |
| ［月］のカード……　月のひかりが　いざなう　まよいの道。 | [Tsuki] no kaado... Tsuki no hikari ga izanau mayoi no michi. | The Moon... 　A lost road lit by moonlight. | casinoMsg 158 |
| ［太陽］のカード……　さんさんと　ふりそそぐ　太陽のめぐみ。 | [Taiyou] no kaado... Sansan to furisosogu taiyou no megumi. | The Sun... 　The sun's blessings, shining down. | casinoMsg 160 |

選ばれ**し**者, "the chosen one", is old Japanese. The modern form would be 選ばれ**た**者. You will meet that し in many fantasy games.

～でしょう at the end of a prophecy is "will probably", the same ending a weather forecast uses:

| Japanese | How to read it | English | Message |
|---|---|---|---|
| これは……　次にダイスを振るとき　○　の目が出るでしょう。 | Kore wa... Tsugi ni daisu o furu toki ○ no me ga deru deshou. | This... the next roll of the die will be ○. | casinoMsg 151 |
| これは……　選ばれた人のお店が　建設ラッシュになるでしょう。 | Kore wa... Erabareta hito no omise ga kensetsu rasshu ni naru deshou. | This... the chosen one's shops will have a building boom. | casinoMsg 153 |
| これは……　選ばれた人が　どこかとおくに　飛ばされるでしょう。 | Kore wa... Erabareta hito ga dokoka tooku ni tobasareru deshou. | This... the chosen one will be sent far away. | casinoMsg 159 |
