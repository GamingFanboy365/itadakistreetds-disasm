# Character talk files (`msg/chara/`)

Opponents' in-game lines live in `msg/chara/`. They come in two sets that use
the same layout:

| Set | Talk files | Per-character table | Shared tables |
|---|---|---|---|
| AI opponents | `AITalk<Name>.itms` ×22 | `AITalk<Name>.ena` | `msgBranchData.bin`, `msgBranchOfsData.bin` |
| `Ojama` characters | `OjamaTalk<Name>.itms` ×3 (`Juel`, `Hoimi`, `Jugemu`) | `OjamaTalk<Name>.ena` | `msgBranchDataOja.bin`, `msgBranchOfsDataOja.bin` |

The code finds all 54 paths through the pointer table `gTalkMsgFilePaths`
(`0x020BE440`). It holds the 25 `.itms` files first (indices 0–24: 22 AI, then
3 Ojama), the matching 25 `.ena` files at 25–49 in the same order, then
`msgBranchData.bin`, `msgBranchOfsData.bin`, `msgBranchDataOja.bin` and
`msgBranchOfsDataOja.bin` at 50–53.

## Messages and branches

Every talk file in a set holds the same number of message slots: 1245 for
AI, 43 for Ojama (see [itms.md](itms.md); these files use the u32 offset
table). The slots are grouped into **branches**: runs of consecutive slots that
are alternatives for the same moment. A branch has 1, 2, 3 or 10 slots in the
AI set and 1, 3 or 4 in the Ojama set. There are 1204 AI branches and 31 Ojama
branches.

A character either has a line for every slot of a branch or leaves every slot
empty. This holds for all 25 characters.

### `msgBranchData*.bin`: slots per branch

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | u16 | `n`, the number of branches (1204 / 31) |
| 0x02 | u8[n] | number of message slots in each branch |

The counts add up to the number of slots in the talk files (1245 / 43). Branch
`i` starts at slot `count[0] + … + count[i-1]`.

No code that reads these two files has been found yet. The game uses the
`Ofs` table below to go from a slot to its branch.

### `msgBranchOfsData*.bin`: branch of each slot

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | u16 | unknown (`0x6AFE` in the AI file, `0x0081` in the Ojama file) |
| 0x02 | u16 | 0 in both files |
| 0x04 | u16[slots] | branch index of each message slot |

The entries are exactly what the branch counts above produce: `0, 1, 2, 2, 2,
2, 3, …`. `ov00_func_0220DF3C`, which is `AITalk_GetMessageBranch`, takes
`(this, slot)`. It opens `msgBranchOfsData.bin` or `msgBranchOfsDataOja.bin`,
seeks to `4 + 2 * slot` and reads one u16. Which file it opens depends on the
value at `[[this + 0x60] + 0x160]`: below 4 it opens the AI file, 4 or more the
Ojama file.

### `<Name>.ena`: which branches a character uses

| Offset | Type | Meaning |
|---|---|---|
| 0x00 | u8[n] | for each branch: `0` if this character has no line there, otherwise the branch's slot count |

The size is one byte per branch: 1204 bytes for every `AITalk*.ena` and 31 for
every `OjamaTalk*.ena`. A non-zero value always equals the branch's count in
`msgBranchData*.bin`. It is also exactly the number of non-empty messages the
character's `.itms` has in that branch.

`ov00_func_0220D500`, which is `AITalk_GetBranchMessageCount`, takes `(this,
character, slot)`. It calls `this`'s virtual function at offset `0x78`, which
the vtable at `0x02227B28` maps to `AITalk_GetMessageBranch`. That gives the
slot's branch. It then opens the `.ena` at `gTalkMsgFilePaths[25 + character]`,
seeks to the branch index and returns the byte there. So `character` is the
same 0–24 index that `Msg_LoadTalkString` takes as its file number.

Both functions sit in the same vtable (slots 15 and 30) in ov00.

## For translators

* An empty slot is left out on purpose: the matching `.ena` byte is 0, so the
  game does not use that slot for that character. Filling a slot in only does
  something if the `.ena` byte is changed too.
* Changing the number of slots in a branch would mean updating the talk files
  of all 22 (or 3) characters, `msgBranchData*.bin`, `msgBranchOfsData*.bin`
  and every `.ena` together. Keeping the slot layout and editing only the text
  avoids that.

## What some slots are for

Slots of the 1245-slot files whose use has been traced in ov00:

| Slots | Said when | Picked by |
|---|---|---|
| 0–2, 4–7, 9–15 | a turn in the first round, one slot per board (s8 table `0x02222E20`, by map) | `AITalk_PickRouteAheadMsg` |
| 330 / 331 | the character owns all of / buys the first shop in their home district (`0x02222ED8`) | `AITalk_PickEndMsg` |
| 479–658 | remarks on single dress-up items: 479 + 2n, and 480 + 2n for a girl (n = index in the u8 table `0x02223214`) | `AITalk_PickVsTurnMsg` |
| 659–734 | remarks on matching head and outfit: 659 + 2n, and 660 + 2n for a girl (n = row of the s8[4] table `0x02222E40`) | `AITalk_PickVsTurnMsg` |
| 735–1244 | conversations between two characters: 735 + 102 × moment + 51 for a girl + pair (table `0x02222F88`) | `AITalk_PickVsTableMsg` |

The wiki has pages on the [home districts](../../wiki/home_districts.md), the
[clothes](../../wiki/dress_up_shop.md) and the
[conversations](../../wiki/conversations.md).
