#!/usr/bin/env python3
"""Dump the board maps from your own extracted ROM (bring your own ROM).

    tools/boards.py <extract dir> <out dir>

The 16 board maps live in overlays 4-19 (data only). For each one this writes
board_NN.txt (header, districts, squares, links) and board_NN.svg (a
schematic: squares at their grid positions, lines for the links). The layout
of the data and the code that reads each field are in docs/formats/board.md.
Strings (board, district and shop names, square-type labels) are printed as
the ROM has them.
"""
import json, os, struct, sys

ARM9_BASE = 0x02000000
MAP_TABLE = 0x020BD770       # const MapData *[15], indexed by map id (BoardMap_Load callers)
OVL_TABLE = 0x020BB780       # Overlay_LoadEntry: 16-byte entries {slot, 0, overlay id, entry fn}
OVL_FIRST_MAP = 0x0C         # Overlay_LoadEntry(map + 0xC) before BoardMap_Load / MapPreview_Build
EXTRA_ENTRY = 0x1B           # MapPreview_BuildOverlay1B: Overlay_LoadEntry(0x1B), map at 0x0224E7A4
EXTRA_MAP = 0x0224E7A4
TYPE_LABELS = 0x020B68F0     # SquareType_GetLabel: 8-byte entries {UTF-16 string, msg id}
NUM_LABELS = 0x18            # SquareType_GetLabel returns entries 0-0x17
ALT_LINK_MAPS = (6, 8, 11)   # BoardMapObj_GetExitMask keeps its link-set argument for these maps


class Mem:
    def __init__(self, blobs):
        self.blobs = blobs           # [(base, bytes)]

    def bytes(self, a, n):
        for b, d in self.blobs:
            if b <= a and a + n <= b + len(d):
                return d[a - b:a - b + n]
        raise ValueError('address %#x not mapped' % a)

    def u32(self, a):
        return struct.unpack('<I', self.bytes(a, 4))[0]

    def utf16(self, a, limit=64):
        out = []
        for i in range(limit):
            c = struct.unpack('<H', self.bytes(a + 2 * i, 2))[0]
            if c == 0:
                break
            out.append(chr(c))
        return ''.join(out)


def load(src):
    lay = json.load(open(os.path.join(src, 'layout.json')))
    arm9 = open(os.path.join(src, 'arm9.bin'), 'rb').read()
    ovl = {o['id']: o for o in lay['overlays']}
    def ov(i):
        return (ovl[i]['ram'], open(os.path.join(src, 'overlay', 'overlay_%04d.bin' % i), 'rb').read())
    a9 = Mem([(ARM9_BASE, arm9)])
    def entry_overlay(e):
        return struct.unpack_from('<4I', arm9, OVL_TABLE - ARM9_BASE + 16 * e)[2]
    boards = []
    for m in range(15):
        oid = entry_overlay(OVL_FIRST_MAP + m)
        boards.append((m, oid, a9.u32(MAP_TABLE + 4 * m), Mem([ov(oid), (ARM9_BASE, arm9)])))
    oid = entry_overlay(EXTRA_ENTRY)
    boards.append((None, oid, EXTRA_MAP, Mem([ov(oid), (ARM9_BASE, arm9)])))
    labels = []
    for t in range(NUM_LABELS):
        s, msg = struct.unpack_from('<II', arm9, TYPE_LABELS - ARM9_BASE + 8 * t)
        labels.append((a9.utf16(s), msg))
    return boards, labels


def parse(mem, hdr):
    h = mem.bytes(hdr, 0x48)
    b = {'id': struct.unpack_from('<I', h, 0)[0], 'name': mem.utf16(hdr + 4, 13),
         'nd': h[0x1E], 'ns': h[0x1F], 'w': h[0x20], 'h': h[0x21], 'pad': h[0x22:0x24]}
    p_dist, p_sq, p_lay, p_names = struct.unpack_from('<4I', h, 0x24)
    b['vals'] = struct.unpack_from('<5I', h, 0x34)
    b['ptrs'] = (p_dist, p_sq, p_lay, p_names)
    b['districts'] = []
    for i in range(b['nd']):
        d = mem.bytes(p_dist + 0x20 * i, 0x20)
        # only the first +0x1C entries are used (District_GetSquare(i) for
        # i below the count); later slots can hold stale values
        sq = list(struct.unpack_from('<6h', d, 0x10))[:min(d[0x1C], 6)]
        b['districts'].append({'name': mem.utf16(p_dist + 0x20 * i, 8), 'squares': sq,
                               'count': d[0x1C], 'b1d': d[0x1D], 'b1e': d[0x1E:0x20]})
    b['squares'] = []
    names = {}
    for i in range(b['ns']):
        s = mem.bytes(p_sq + 10 * i, 10)
        b['squares'].append({'b0': s[0], 'type': s[1], 'district': s[2], 'b3': s[3],
                             'value': struct.unpack_from('<H', s, 4)[0],
                             'base': struct.unpack_from('<H', s, 6)[0], 'b8': s[8:10]})
    def link(i):
        e = mem.bytes(p_lay + 12 * i, 12)
        return {'x': struct.unpack('b', e[0:1])[0], 'y': struct.unpack('b', e[1:2])[0],
                'b2': e[2], 'b3': e[3], 'next': list(e[4:8]), 'mask': list(e[8:12])}
    b['links'] = [link(i) for i in range(b['ns'])]
    alt = []
    if b['id'] in ALT_LINK_MAPS:
        alt = [link(b['ns'] + i) for i in range(b['ns'])]
    b['alt'] = alt
    shop_idx = sorted({s['b0'] for s in b['squares'] if is_shop_type(s)})
    for k in shop_idx:
        names[k] = mem.utf16(mem.u32(p_names + 4 * k))
    b['shopnames'] = names
    return b


def is_shop_type(s):
    # MsgCC10_InsertSquareName: type 0xB, or type 0xC with byte 2 == 7, takes its
    # name from the header +0x30 table by byte 0. In the map data byte 2 is the
    # district, so only type 0xB is tested here.
    return s['type'] == 0xB


def label(labels, t, mapid):
    if t >= len(labels):
        return '?'
    if t == 0xF and mapid is not None and (mapid < 7 or mapid == 0xE):
        return labels[0x15][0]               # SquareType_GetLabel: 0xF -> entry 0x15 on these maps
    if t == 0x11 and mapid == 8:
        return '%s / %s' % (labels[0x16][0], labels[0x17][0])   # picked by board data +0x1C0 at run time
    return labels[t][0]


def fmt_links(l):
    nx = ' '.join('--' if n == 0xFF else '%2d' % n for n in l['next'])
    mk = ' '.join('%x' % m for m in l['mask'])
    return 'pos %3d,%3d  next [%s]  mask [%s]' % (l['x'], l['y'], nx, mk) + \
        ('' if (l['b2'], l['b3']) == (0, 0) else '  +2/+3 %02x %02x' % (l['b2'], l['b3']))


def write_txt(path, m, oid, hdr, b, labels):
    L = []
    title = 'map %d' % m if m is not None else 'overlay-only map'
    L.append('# Board %s: overlay %d, data at %#010x' % (title, oid, hdr))
    L.append('# Generated by tools/boards.py from your ROM; field layout in docs/formats/board.md')
    L.append('')
    L.append('header +0x00 map id            %d' % b['id'])
    L.append('header +0x04 name (UTF-16)     %s' % (b['name'] or '(empty)'))
    L.append('header +0x1E districts         %d' % b['nd'])
    L.append('header +0x1F squares           %d' % b['ns'])
    L.append('header +0x20/+0x21 extent      %d x %d  (x24 -> map +0x1E/+0x20)' % (b['w'], b['h']))
    v = b['vals']
    L.append('header +0x34 default target    %d  (map +0x5C = board data +0x1B4 -> target +0x128 in ScenePark_Update; MapSelect_PrintMapValue "%%dG")' % v[0])
    L.append('header +0x38 dice maximum      %d  (board data +0x1B8 -> dice +0x24)' % v[1])
    L.append('header +0x3C starting cash     %d  (board data +0x1BC -> Player_Init)' % v[2])
    L.append('header +0x40 prize money base  %d  (board data +0x1AC, Player_CalcPrizeMoney)' % v[3])
    L.append('header +0x44 prize money step  %d  (board data +0x1B0, per level above 1)' % v[4])
    L.append('')
    L.append('## Districts (0x20 bytes each)')
    for i, d in enumerate(b['districts']):
        sq = ['--' if x in (-1, 0xFF) else str(x) for x in d['squares']]
        L.append('%2d  %-10s squares %-24s  +0x1C %d  +0x1D %d' % (
            i, d['name'], ','.join(sq), d['count'], d['b1d']))
    L.append('')
    L.append('## Squares (10 bytes each) and links (12 bytes each)')
    L.append(' #  type label            dist  +0  value  base  links')
    for i, (s, l) in enumerate(zip(b['squares'], b['links'])):
        lab = label(labels, s['type'], b['id'] if m is not None else None)
        dist = str(s['district']) if s['type'] == 0xB else '-'
        nm = ''
        if s['type'] == 0xB:
            nm = '  shop name %s' % (b['shopnames'].get(s['b0']) or '(empty)')
        L.append('%2d  %2d   %-16s %4s  %2d  %5s %5s  %s%s' % (
            i, s['type'], lab, dist, s['b0'],
            s['value'] or '-', s['base'] or '-', fmt_links(l), nm))
    if b['alt']:
        L.append('')
        L.append('## Second link set (entries n.. of the link table; BoardMapObj_GetExitMask)')
    for i, l in enumerate(b['alt']):
        L.append('%2d  %s' % (i, fmt_links(l)))
    open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')


TYPE_COL = {0xB: '#e8a33d', 0xC: '#bbbbbb', 9: '#4a7fd4'}


def write_svg(path, b, labels, mapid):
    S, P = 16, 24
    xs = [l['x'] for l in b['links']]
    ys = [l['y'] for l in b['links']]
    x0, y0 = min(xs), min(ys)
    W = (max(xs) - x0) * S + 2 * P
    H = (max(ys) - y0) * S + 2 * P
    def at(l):
        return P + (l['x'] - x0) * S, P + (l['y'] - y0) * S
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="sans-serif" font-size="8">' % (W, H),
           '<rect width="100%" height="100%" fill="#ffffff"/>']
    seen = set()
    for i, l in enumerate(b['links']):
        for n in l['next']:
            if n == 0xFF or n >= len(b['links']) or (min(i, n), max(i, n)) in seen:
                continue
            seen.add((min(i, n), max(i, n)))
            (a, c), (d, e) = at(l), at(b['links'][n])
            out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#888" stroke-width="2"/>' % (a, c, d, e))
    for i, (s, l) in enumerate(zip(b['squares'], b['links'])):
        x, y = at(l)
        col = TYPE_COL.get(s['type'], '#7cc47c')
        out.append('<g><title>%d: type %d %s</title>' % (i, s['type'], label(labels, s['type'], mapid)))
        out.append('<rect x="%d" y="%d" width="14" height="14" fill="%s" stroke="#333"/>' % (x - 7, y - 7, col))
        out.append('<text x="%d" y="%d" text-anchor="middle">%d</text></g>' % (x, y + 3, i))
    out.append('</svg>')
    open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    boards, labels = load(src)
    for m, oid, hdr, mem in boards:
        b = parse(mem, hdr)
        stem = 'board_%02d' % m if m is not None else 'board_ov%02d' % oid
        write_txt(os.path.join(out, stem + '.txt'), m, oid, hdr, b, labels)
        write_svg(os.path.join(out, stem + '.svg'), b, labels, b['id'] if m is not None else None)
    print('boards=%d -> %s' % (len(boards), out))


if __name__ == '__main__':
    main()
