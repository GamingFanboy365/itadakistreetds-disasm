#!/usr/bin/env python3
"""The names in each board's data (overlays 4-18): board, districts, shops.

usage: boardnames.py [--extract build/extract]     (lists them)

The ARM9 table at 0x020BD770 points at the board data of overlays 4-18 (all
loaded at 0x0224E7A0).  In the board data:
  +0x04  the board's name, a 26-byte field (BoardMap_Load copies it)
  +0x1E  number of districts
  +0x24  -> the districts, 0x20 bytes each, the name a 16-byte field at +0
         (District_InitFromMapData copies 8 halfwords)
  +0x30  -> the shop names, a table of pointers indexed by a square's shop
         type (MsgCC10_InsertSquareName, MisePanel_UpdateTexts via the
         game state's +0x1CC); entry 0 is an empty string
The shop table's length is not stored: entries are read while they point
into the overlay.
"""
import argparse, json, os, struct

ARM9 = 0x02000000
TABLE = 0x020BD770
FIRST, LAST = 4, 18

def u16z(d, off):
    end = off
    while d[end:end+2] != b'\0\0': end += 2
    return d[off:end].decode('utf-16-le')

def load(extract):
    """{'ovNN': {'base', 'name', 'districts', 'shops'}}: addresses (RAM)"""
    a9 = open(os.path.join(extract, 'arm9.bin'), 'rb').read()
    ram = {o['id']: o['ram'] for o in json.load(open(os.path.join(extract, 'layout.json')))['overlays']}
    out = {}
    for i, ov in enumerate(range(FIRST, LAST + 1)):
        d = open(os.path.join(extract, 'overlay', 'overlay_%04d.bin' % ov), 'rb').read()
        base = ram[ov]
        o = struct.unpack_from('<I', a9, TABLE - ARM9 + 4 * i)[0] - base
        dist = struct.unpack_from('<I', d, o + 0x24)[0]
        shops, t = [], struct.unpack_from('<I', d, o + 0x30)[0] - base
        while True:
            p = struct.unpack_from('<I', d, t)[0]
            if not base <= p < base + len(d): break
            shops.append(p); t += 4
        out['ov%02d' % ov] = {'base': base, 'data': d, 'name': base + o + 4,
                              'districts': [dist + 0x20 * k for k in range(d[o + 0x1E])],
                              'shops': [p for p in shops if u16z(d, p - base)]}
    return out

def kind(boards, mod, addr):
    """'name', 'district' or 'shop' for a string of a board overlay, else None"""
    b = boards.get(mod)
    if not b: return None
    if addr == b['name']: return 'name'
    if addr in b['districts']: return 'district'
    if addr in b['shops']: return 'shop'
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--extract', default='build/extract')
    a = ap.parse_args()
    for mod, b in load(a.extract).items():
        s = lambda p: u16z(b['data'], p - b['base'])
        print('%s %08X %s' % (mod, b['name'], s(b['name'])))
        for p in b['districts']: print('  district %08X %s' % (p, s(p)))
        for p in sorted(set(b['shops'])): print('  shop     %08X %s' % (p, s(p)))

if __name__ == '__main__':
    main()
