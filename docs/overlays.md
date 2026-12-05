# Overlays

What each ARM9 overlay contains, judged only from the file paths and strings
its code references (from `tools/xref.py`). "Function count" is what the
disassembler found. Purposes are kept to what that evidence shows; anything
unconfirmed is marked as such.

| Overlay | Load address | Functions | Evidence | Contents |
|---|---|---:|---|---|
| ov00 | 0x021CA160 | 1803 | `/sys/chancecard.bin`, `/sys/bg/chance_*.isc`, `/sys/bg/kyoubai_*.isc` (競売 = auction), `tutorial/rule` | The board game itself: chance cards, auctions, rules tutorial |
| ov01 | 0x021CA160 | 1051 | `/Other_scene/shop`, `avatar_select`, `collection`, `avatar_trade`, `lobby` | Menus and other scenes: shop, avatar selection/trade, collection, lobby |
| ov02 | 0x021CA160 | 199 | `/Other_scene/result_prize/…`, `/Other_scene/ending/…` (`staff_roll_04.icg`) | Results / prize screens and the ending (staff roll) |
| ov03 | 0x021CA160 | 1112 | `MELCO`, `ESSID-AOSS` (Buffalo AOSS setup), layout files `char/*.nsc.l` | Nintendo Wi-Fi Connection settings utility (with the AOSS one-touch setup library) |
| ov04–ov19 | 0x0224E7A0 | 0–39 each | ov06 `Effect/eff_data.bin`, ov12 `/map/map_data.bin`, ov17 `hontai`; the rest reference no strings | Small overlays sharing one slot; purposes not yet identified. ov19 contains no code the disassembler could find |
| ov20 | 0x02251120 | 17 | `/casino/casino1/…`: two cabinets, いただきスロット (Slime payouts) and SUPER ITADAKI SLOT (Goomba payouts), with the payout tables (`777` 500G×Lv, WARP, 株×5) | **いただきスロット**, the slot machine |
| ov21 | 0x02251120 | 116 | `/casino/casino2/…`: three warp pipes under "WELCOME TO WARP ZONE ! 1 2 3" | **あみだドカン** |
| ov22 | 0x02251120 | 111 | `/casino/casino4/…`; UTF-16 tarot fortune strings ("…のお店が　お休みになります。", "現在　最下位の人…") | **銀のタロット** |
| ov23 | 0x02251120 | 90 | `/casino/casino3/…` (also the `casino1` lower-screen table); UTF-16 monster names (おばけきのこ, はぐれメタル, やまたのおろち, ドラゴン …) | **モンスターコロシアム** |

The casino screens were identified by drawing their `.isc` tile maps with
their `.icg` tiles and `.icl` palettes. `casinoMsg.itms` (202 messages) follows
the same order: 0–37 slots (30–37 the Goomba version), 38–64 あみだドカン,
65–114 モンスターコロシアム, 115–201 銀のタロット. Some tarot results are
shown by ov00 code (`casinoMsg` 172, 187, 194 from `ov00_func_021D36A4` and
`ov00_func_021D30DC`). Outside descriptions of the four games
(e.g. Super Mario Wiki's pages *Itadaki Slot*, *Amida Dokan*, *Monster
Colosseum*, *Gin no Tarot*) match.
