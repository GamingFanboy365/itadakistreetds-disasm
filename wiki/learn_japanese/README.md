# Learn Japanese from Itadaki Street DS

[Wiki index](../README.md)

This game talks. It has about 8,700 messages, 25 characters who never stop chattering, 100 cards, a casino, a fortune-teller and a wardrobe with 182 things in it. And the people who made it named hundreds of its files, sounds and 3D parts in Japanese, typed with our letters.

That makes it a rather good Japanese course. The sentences are short, they come round again and again, and you always know what they are about: somebody wants your money.

You need no Japanese to start. Every line comes with its reading and its English.

## The lessons

1. [The letters](letters.md): hiragana, katakana, and the cast to practise on.
2. [Internal names](internal_names.md): the words hidden in the file names, sounds and 3D models. The land, the body, clothes, tools.
3. [Money and the board](money.md): shops, stocks, squares, awards.
4. [Numbers](numbers.md): counting money, shops, turns and dice.
5. [Grammar](grammar.md): twenty patterns, all with lines from the game.
6. [Phrases for the board](phrases.md): a whole match, the arcade, the Monster Colosseum and the Silver Tarot.
7. [The Venture cards](cards.md): all 100, with readings.
8. [How the characters talk](characters.md): who says "I" how, storybook princesses, villains, and a lesson in Kansai dialect.
9. [Sound words](sounds.md): わくわく, どきどき, and who laughs how.
10. [Menus and messages](menus.md): saving, connecting, being polite.
11. [Places and things](things.md): every board, district, tour and piece of clothing.
12. [The kanji, part 1](kanji.md) and [part 2](kanji_more.md): all 412 kanji in the game's messages.

In a hurry? Read the letters, then money, then the phrases. With those three you can follow a match.

## How to read the tables

- **○○** is a blank that the game fills in, usually a name. Japanese people do write it that way, and say *marumaru*. **○** alone is a number.
- **"Message"** says where the line is: the text file and the number in it. `AITalkMario 29` is message 29 in Mario's file.
- **"How to read it"** writes the Japanese in our letters. Long vowels are written out, so *ou* and *oo* are a long o, and *ii* is a long i. は, へ and を are written *wa*, *e* and *o* where they are said that way.
- **(?)** after a reading means that the game never shows the word in kana and we could not confirm how it is read.
- **The English** is the text of this repository's [English patch](../../english/). It says what the line means in the game, not word for word. Slangy English stands for slangy Japanese.

### Saying it

The vowels are short and clean: **a** as in *father*, **i** as in *ski*, **u** as in *flute*, **e** as in *pet*, **o** as in *more*. Every beat gets the same time. **r** is a quick tap of the tongue, somewhere between r, l and d, which is why Luigi is ルイージ *Ruiiji*. A **u** or **i** between two quiet sounds almost disappears: *desu* sounds like "dess".

## The whole script

These pages quote several hundred of the messages, not all of them. The script belongs to the game's makers, so this repository does not hold a copy. Your own ROM does, though, and one command turns it into a phrase book of every message, Japanese and English side by side:

```bash
make phrasebook
```

It needs your own ROM, set up as the [main README](../../README.md) explains. The pages land in `build/phrasebook/`, one per text file, with the same message numbers as in these lessons. That folder is never committed.

## Where the words come from

All the Japanese is from the game: its messages, its labels, and the names of its files, sounds and models. Three things are not. The tables of kana and numbers are ordinary Japanese, a few words are there to explain others, and some example words in the kanji lists do not appear in the game.

The meanings of the words are our own wording. We checked readings and meanings against two free dictionaries, [JMdict and KANJIDIC2](https://www.edrdg.org/), and the origins of some Mario names against the [Super Mario Wiki](https://www.mariowiki.com/). The readings of whole sentences were made with a program and then proofread, so a slip is possible. If you find one, tell us.
