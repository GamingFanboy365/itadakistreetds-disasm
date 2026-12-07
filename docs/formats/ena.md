# `.ena`: messages per talk branch (`msg/chara/`)

There is one `.ena` beside each character-talk [`.itms`](itms.md): 22
`AITalk*.ena` of 1,204 bytes and 3 `OjamaTalk*.ena` of 31 bytes. They are
entries 25–49 of `gTalkMsgFilePaths` (arm9 0x020BE440). The table continues with
the four `msgBranch*.bin` files described below.

## Layout

One byte per talk branch, with no header. Byte `b` is the number of non-empty
messages that character's `.itms` has in branch `b`. A message is empty when
its string is just the 2-byte terminator. This holds for every byte of all 25
files when the slots are grouped by the `msgBranchOfsData` table below.

## The branch tables

| file | bytes | layout |
|---|---:|---|
| `msgBranchOfsData.bin` | 2,494 | u32 (0x6AFE, use unknown), then u16 branch number for each of the 1,245 `AITalk` message slots |
| `msgBranchOfsDataOja.bin` | 90 | u32 (0x81, use unknown), then u16 branch number for each of the 43 `OjamaTalk` slots |
| `msgBranchData.bin` | 1,206 | u16 branch count (1,204), then one byte per branch: the number of slots in it |
| `msgBranchDataOja.bin` | 33 | u16 branch count (31), then one byte per branch: the number of slots in it |

The branch numbers rise with the slot number. For both sets, the number of
slots with each branch number equals the matching `msgBranchData` byte.
The `.ena` byte is always at most that count, because a character can leave
slots in a branch empty.

## Readers (ov00)

* `AITalk_GetMessageBranch(slot)` opens `msgBranchOfsData.bin`, or
  `msgBranchOfsDataOja.bin` when the value at +0x160 of the object at +0x60
  is 4 or more, and reads the u16 at 4 + 2 × `slot`.
* `AITalk_GetBranchMessageCount(character, slot)` gets the branch from that
  function (through vtable +0x78), opens the `.ena` at
  `gTalkMsgFilePaths[25 + character]`, seeks to the branch and returns the
  byte.
* `AITalk_ClearBranchUsed` takes that count (through vtable +0x3C) and clears
  that many consecutive bits of the bitmap at +0xBEC, starting from the bit
  number it was passed.

No code was found that opens `msgBranchData.bin` or `msgBranchDataOja.bin`.
Their paths are only entries 50 and 52 of `gTalkMsgFilePaths`.
