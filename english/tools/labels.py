#!/usr/bin/env python3
"""Rebuild menu labels drawn as sprites (.knce cells + .knch tiles) in English.

usage: labels.py <files dir of the extracted ROM> <out files dir> [--cfg labels.cfg] [--font labelfont.txt]
       labels.py --preview <out.png> [--extract build/extract]   (every label as the game draws it)

The menus' labels (ツアーモード, フリープレイ and the rest) are sprite cells
made of 16x16 pieces, one katakana or kanji each, out of a shared set of
pieces: ツアーモード is ツ, ア, ー, モ, ー, ド (two pieces are one tile).  A
selected label switches between two cells, the second with every other piece
one pixel higher or lower, so the letters bob.

The English labels are made the same way: one 16x16 piece per letter, drawn
from english/graphics/labelfont.txt in the original labels' colours (the
outline, a gradient from top to bottom, the shading on the right and bottom
edges; colours are palette indices, so a label keeps the palette row its
cell had: orange when selected, green or grey otherwise).

english/graphics/labels.cfg names, for each sprite, the cells to rebuild and
their English:  "<cell> <text>", or "<cell> ~<text>" for the bobbing copy;
"style title" before cells draws them in the panel titles' colours.
A label may have lines ("|"), colours by palette row ("{N}") and lifted
letters ("^"); "centre x y" and "keepunits" (labels.cfg's header) are for the
tour names, logos whose colours are palette rows.
"<cell> =[x,y,w,h] <text>" (or =[all], the whole cell) instead writes the text, in the message font's
letters, into the cell's own pixels: the box (from the cell's top-left) is
cleared to the background and the text centred in it (a balloon's words).
A new cell is centred where the old one was, on the same line, with the
first entry's palette row and priority.  The pieces only the rebuilt cells
used are freed; the letters go to freed tiles, so the tile file keeps its
size and every other cell keeps its tiles (an error if they do not fit).
"""
import argparse, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.dirname(HERE)
ROOT = os.path.dirname(ENG)

# OAM shape/size -> pixels (as tools/assets.py)
OBJ_SIZE = {(0, 0): (8, 8), (0, 1): (16, 16), (0, 2): (32, 32), (0, 3): (64, 64),
            (1, 0): (16, 8), (1, 1): (32, 8), (1, 2): (32, 16), (1, 3): (64, 32),
            (2, 0): (8, 16), (2, 1): (8, 32), (2, 2): (16, 32), (2, 3): (32, 64)}

# ---------------------------------------------------------------- font

TOP = 3                       # font row 0 is piece row 3, as in the originals
# Colour schemes (palette indices) copied from the originals: fill by piece
# row, the shade a fill pixel takes on the letter's right and bottom edge,
# and the outline above/left and below/right of the letter.
STYLES = {
    # the labels (ツアーモード...): yellow to orange when selected
    'label': {'fill': {3: 0xf, 4: 0xf, 5: 0xf, 6: 0xe, 7: 0xe, 8: 0xc, 9: 0xc, 10: 0xa, 11: 0xa, 12: 0xa,
                       13: 0x6, 14: 0x6},
              'shade': {0xf: 0xd, 0xe: 0xb, 0xc: 0x8, 0xa: 0x6, 0x6: 0x4}, 'out': (0x1, 0x9)},
    # small words on the bottom screen (はい, いいえ, 終了する): white, navy outline
    'small': {'fill': {y: 0x1 for y in range(3, 15)}, 'shade': {0x1: 0x2}, 'out': (0x3, 0x3)},
    # the panel titles (メインメニュー...): white to beige, dark brown outline
    'title': {'fill': {3: 0xf, 4: 0xf, 5: 0xf, 6: 0xf, 7: 0xe, 8: 0xe, 9: 0xe, 10: 0xd, 11: 0xd, 12: 0xd,
                       13: 0xd, 14: 0xd},
              'shade': {0xf: 0xe, 0xe: 0xd, 0xd: 0xc}, 'out': (0x1, 0x1)},
    # the tour names (tour_mode/v128_tour_font, _font2): every palette row 8-15
    # is one colour from light (1) to dark (5), outlined in 6, so a letter takes
    # its colour from the palette row it is shown with ({N} in the text); a
    # second ring of outline on the right and bottom, as the kana's thick edge
    'tour': {'fill': {3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 1, 9: 2, 10: 2, 11: 3, 12: 3, 13: 3, 14: 3},
             'shade': {1: 3, 2: 4, 3: 4}, 'out': (6, 6), 'thick': True},
}

def load_font(path):
    g, cur = {}, None
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        if line.startswith('== '):
            p = line.split()
            name = ' ' if p[1] == 'space' else p[1]
            cur = g[name] = {'rows': [], 'w': 0}
            for x in p[2:]:
                if x.startswith('width='): cur['w'] = int(x[6:])
        elif cur is not None and line and not line.startswith('#'):
            if set(line) - set('#.'): sys.exit('%s:%d: only # and . in a glyph row' % (path, n))
            cur['rows'].append(line)
        elif cur is not None and line.startswith('#') and set(line) <= set('#.'):
            cur['rows'].append(line)
    for k, v in g.items():
        v['w'] = max([v['w']] + [len(r) for r in v['rows']])
        if len(v['rows']) > 16 - TOP - 1 or v['w'] > 14:
            sys.exit('%s: glyph %r larger than a 16x16 piece with its outline' % (path, k))
    return g

# text written into a cell's own pixels ("<cell> =[x,y,w,h] <text>"), after an
# "ink" line: font=12 (english/font/latin12.txt, the message font: letters and
# their shadow), font=10 (english/font/latin10.txt, the 10x10 sprite font:
# letters, shadow and an outline around both), and the palette indices of
# letter, shadow, outline and the background the box is cleared to (bg=0:
# transparent).
INK = {'font': 12, 'letter': 0x3, 'shadow': 0x2, 'outline': None, 'bg': 0x1, 'clear': 0, 'fill': 0, 'wipe': '', 'solid': 0, 'words': '', 'glow': '', 'pin': 0, 'keep': 0, 'grow': 0}
FONTS = {}

def glyph_piece(gl, style='label'):
    """16x16 palette indices of one letter: the letter from column 1, its outline around it"""
    st = STYLES[style]
    pts = {(1 + x, TOP + y) for y, r in enumerate(gl['rows']) for x, c in enumerate(r) if c == '#'}
    px = [[0] * 16 for _ in range(16)]
    for x, y in pts:
        f = st['fill'][y]
        px[y][x] = st['shade'][f] if (x + 1, y) not in pts or (x, y + 1) not in pts else f
    for y in range(16):
        for x in range(16):
            if (x, y) in pts: continue
            if any((x + dx, y + dy) in pts for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                px[y][x] = st['out'][1] if {(x - 1, y), (x, y - 1), (x - 1, y - 1)} & pts else st['out'][0]
    if st.get('thick'):
        ring = {(x, y) for y in range(16) for x in range(16) if px[y][x] and (x, y) not in pts}
        for y in range(16):
            for x in range(16):
                if not px[y][x] and {(x - 1, y), (x, y - 1), (x - 1, y - 1)} & ring:
                    px[y][x] = st['out'][1]
    return px

def piece_bytes(px):
    """a 16x16 4bpp piece in the order the OAM reads it (1D mapping: four 8x8 tiles)"""
    out = b''
    for ty in range(2):
        for tx in range(2):
            for y in range(8):
                row = px[ty * 8 + y][tx * 8:tx * 8 + 8]
                out += bytes(row[i] | row[i + 1] << 4 for i in range(0, 8, 2))
    return out

def load_msgfont(path, size):
    """latin12.txt / latin10.txt: rows of '#' (letter), 'o' (shadow drawn by hand), '.'"""
    g, cur = {}, None
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.startswith('== '):
            p = line.split()
            cur = g[' ' if p[2] == 'space' else p[2]] = {'rows': [], 'w': None}
            for x in p[3:]:
                if x.startswith('width='): cur['w'] = int(x[6:])
        elif cur is not None and line and set(line) <= set('#.o'):
            cur['rows'].append(line)
    for v in g.values():
        if v['w'] is None:
            n = max(len(r) for r in v['rows'])
            v['w'] = n + 1 if size == 12 else n + 2   # 12: + the shadow column; 10: + shadow, outline
    return g

def msgfont(size):
    if size not in FONTS:
        FONTS[size] = load_msgfont(os.path.join(ENG, 'font', 'latin%d.txt' % size), size)
    return FONTS[size]

def msg_text(text, size, gap=1, outline=False):
    """{(x, y): 'letter' | 'shadow' | 'outline'} of a line, and its width.
    12: the message font's look, a gap after each glyph; 10: the sprite
    font's, each glyph from column 1 after its outline column, the next one's
    outline on this one's (gap 0 packs them one pixel tighter)."""
    mf = msgfont(size)
    px, x = {}, 0 if size == 12 else 1
    for ch in text:
        if ch not in mf: sys.exit('latin%d.txt has no %r (in %r)' % (size, ch, text))
        gl = mf[ch]
        hand = any('o' in r for r in gl['rows'])
        for y, r in enumerate(gl['rows']):
            for xx, c in enumerate(r):
                if c == '#': px[x + xx, y + (0 if size == 12 else 1)] = 'letter'
                elif c == 'o': px.setdefault((x + xx, y), 'shadow')
        if not hand:
            for y, r in enumerate(gl['rows']):
                for xx, c in enumerate(r):
                    q = (x + xx + 1, y + 1 + (0 if size == 12 else 1))
                    if c == '#' and px.get(q) != 'letter': px[q] = 'shadow'
        x += gl['w'] + (gap if size == 12 else gap - 1)
    if size == 10 or outline:
        if size == 12:                           # room for the outline on the left and top
            px = {(a + 1, b + 1): k for (a, b), k in px.items()}
        for (a, b) in [q for q in px]:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    px.setdefault((a + dx, b + dy), 'outline')
        return px, max(a for a, _ in px) + 1
    return px, x - gap

# ---------------------------------------------------------------- sprite files

def blocks(d):
    out, o = [], 4
    while o + 4 <= len(d):
        n = struct.unpack_from('<I', d, o)[0]
        if n < 4 or o + n > len(d): break
        out.append((o, n)); o += n
    return out

def read_cells(d, b):
    first = struct.unpack_from('<H', d, b + 4)[0]
    res = []
    for i in range((first - 4) // 2):
        c = b + struct.unpack_from('<H', d, b + 4 + 2 * i)[0]
        k = struct.unpack_from('<H', d, c)[0]
        res.append([list(struct.unpack_from('<3H', d, c + 2 + 6 * j)) for j in range(k)])
    return res

def write_cells(cells):
    body, offs, pos = b'', [], 4 + 2 * len(cells)
    for c in cells:
        rec = struct.pack('<H', len(c)) + b''.join(struct.pack('<3H', *e) for e in c)
        offs.append(pos); body += rec; pos += len(rec)
    if pos > 0xFFFF: sys.exit('cells block too large')
    blk = b''.join(struct.pack('<H', o) for o in offs) + body
    blk += b'\0' * (-(4 + len(blk)) % 4)
    return struct.pack('<I', 4 + len(blk)) + blk

def knch_split(c):
    if c[:4] != b'KnCH': sys.exit('not a KnCH file')
    hs, n = struct.unpack_from('<HH', c, 8)
    return 4 + hs, n

def units_of(entry, unit):
    a0, a1, a2 = entry
    w, h = OBJ_SIZE[(a0 >> 14, a1 >> 14)]
    nbytes = w * h * (8 if a0 & 0x2000 else 4) // 8
    t = a2 & 0x3FF
    return range(t, t + max(1, (nbytes + unit - 1) // unit))

def grow_cell(cell, w):
    """one row of 16-high pieces, w wide, from the cell's left edge and top
    (the first piece's mode, palette row and priority)"""
    ps = cell_pieces(cell, 32)
    x, y = min(p[0] for p in ps), min(p[1] for p in ps)
    if any(p[3] != 16 or p[1] != y for p in ps): sys.exit('grow=: not a row of 16-high pieces')
    a0b, a2b = cell[0][0] & 0x0C00, cell[0][2] & 0xFC00
    out = []
    for pw, shape, size in ((32, 1, 2), (16, 0, 1), (8, 2, 0)):
        while w >= pw and (pw == 32 or w < 2 * pw):
            out.append([shape << 14 | a0b | (y & 0xFF), size << 14 | (x & 0x1FF), a2b])
            x += pw; w -= pw
    if w: sys.exit('grow=: the width is not a multiple of 8')
    return out

def cell_pieces(cell, unit):
    """(x, y, w, h, byte offset of the tiles, hflip, vflip, 8bpp) of each piece, top first"""
    out = []
    for a0, a1, a2 in cell:
        if a0 & 0x0100: sys.exit('affine piece: not supported')
        w, h = OBJ_SIZE[(a0 >> 14, a1 >> 14)]
        y = a0 & 0xFF; y -= 256 if y >= 128 else 0
        x = a1 & 0x1FF; x -= 512 if x >= 256 else 0
        out.append((x, y, w, h, (a2 & 0x3FF) * unit, bool(a1 & 0x1000), bool(a1 & 0x2000), bool(a0 & 0x2000)))
    return out

def pixel_addr(pc, sx, sy):
    """(byte, high nibble? or None for an 8bpp piece's whole byte) of the pixel
    at (sx, sy) inside piece pc"""
    x, y, w, h, off, hf, vf, b8 = pc
    if hf: sx = w - 1 - sx
    if vf: sy = h - 1 - sy
    t = (sy // 8) * (w // 8) + sx // 8
    k = (sy % 8) * 8 + sx % 8
    if b8: return off + t * 64 + k, None
    return off + t * 32 + k // 2, k & 1

def get_px(r, b, hi):
    return r[b] if hi is None else r[b] >> 4 if hi else r[b] & 15

def set_px(r, b, hi, n):
    if hi is None: r[b] = n
    elif hi: r[b] = (r[b] & 0x0F) | n << 4
    else: r[b] = (r[b] & 0xF0) | n

def piece_bytes_of(e):
    a0, a1, _ = e
    w, h = OBJ_SIZE[(a0 >> 14, a1 >> 14)]
    return w * h if a0 & 0x2000 else w * h // 2

def load_art(name):
    """english/graphics/art/<name>.txt: a cell drawn as rows of palette indices,
    every row as wide as the cell: a hex digit a pixel ('.' is 0, transparent),
    or for an 8bpp cell two ('..' is 0); ',' (',,') keeps the ROM's pixel, so
    a drawing may change only part of a picture."""
    return [l.rstrip('\n') for l in open(os.path.join(ENG, 'graphics', 'art', name + '.txt'), encoding='utf-8')
            if l.strip() and not l.startswith('#')]

def art_rows(rows, W):
    n = 2 if rows and len(rows[0]) == 2 * W else 1
    out = []
    for r in rows:
        t = [r[i:i + n] for i in range(0, len(r), n)]
        out.append([None if v == ',' * n else 0 if v == '.' * n else int(v, 16) for v in t])
    return out

def paint_art(raw, cell, unit, art, name):
    """Every pixel of the cell from the art: into the top piece there, the
    pieces under it cleared (a kept pixel stays as it is)."""
    pcs = [p[:4] + (0,) + p[5:] for p in cell_pieces(cell, unit)]
    x0 = min(p[0] for p in pcs); y0 = min(p[1] for p in pcs)
    W = max(p[0] + p[2] for p in pcs) - x0; H = max(p[1] + p[3] for p in pcs) - y0
    art = art_rows(art, W)
    if len(art) != H or any(len(r) != W for r in art):
        sys.exit('art %s: the cell is %dx%d, the art %dx%d' % (name, W, H, max(map(len, art)), len(art)))
    for yy in range(H):
        for xx in range(W):
            if art[yy][xx] is None: continue
            top = True
            for k, pc in enumerate(pcs):
                sx, sy = xx + x0, yy + y0
                if pc[0] <= sx < pc[0] + pc[2] and pc[1] <= sy < pc[1] + pc[3]:
                    b, hi = pixel_addr(pc, sx - pc[0], sy - pc[1]); r = raw[k]
                    n = art[yy][xx] if top else 0
                    if hi is None and n > 255 or hi is not None and n > 15:
                        sys.exit('art %s: %x at %d,%d is not a colour of this piece' % (name, n, xx, yy))
                    set_px(r, b, hi, n)
                    top = False
            if top and art[yy][xx]: sys.exit('art %s: no piece at %d,%d' % (name, xx, yy))

def wipe_cell(raw, cell, unit, box, ink):
    """Clear the old words inside a bubble: flood from the box's middle through
    the pixels (as seen, the top piece's) whose colour is one of ink['wipe']
    (hex digits: the inside and the old words' colours) and set each to
    ink['fill'] in the top piece there. The bubble's outline stops it."""
    pcs = [p[:4] + (0,) + p[5:] for p in cell_pieces(cell, unit)]
    x0 = min(p[0] for p in pcs); y0 = min(p[1] for p in pcs)
    W = max(p[0] + p[2] for p in pcs) - x0; H = max(p[1] + p[3] for p in pcs) - y0
    if box == (-1, -1, -1, -1): box = (0, 0, W, H)
    ok = {int(ch, 16) for ch in ink['wipe']}
    def seen(xx, yy):
        sx, sy = xx + x0, yy + y0
        for k, pc in enumerate(pcs):
            if pc[0] <= sx < pc[0] + pc[2] and pc[1] <= sy < pc[1] + pc[3]:
                b, hi = pixel_addr(pc, sx - pc[0], sy - pc[1])
                v = get_px(raw[k], b, hi)
                if v: return v, k, b, hi
        return 0, None, None, None
    start = (box[0] + box[2] // 2, box[1] + box[3] // 2)
    if seen(*start)[0] not in ok: sys.exit('wipe: the box\'s middle %r is not inside' % (start,))
    todo, done, used = [start], {start}, set()
    while todo:
        xx, yy = todo.pop()
        v, k, b, hi = seen(xx, yy)
        if v not in ok: continue
        sx, sy = xx + x0, yy + y0
        for k2, pc in enumerate(pcs):           # the top piece there, transparent or not
            if pc[0] <= sx < pc[0] + pc[2] and pc[1] <= sy < pc[1] + pc[3]:
                b2, hi2 = pixel_addr(pc, sx - pc[0], sy - pc[1]); r = raw[k2]; n = ink['fill']
                set_px(r, b2, hi2, n)
                used.add(k2); break
        for q in ((xx + 1, yy), (xx - 1, yy), (xx, yy + 1), (xx, yy - 1)):
            if 0 <= q[0] < W and 0 <= q[1] < H and q not in done:
                done.add(q); todo.append(q)
    return used

def draw_in_cell(raw, cell, unit, box, text, ink):
    """Clear box (x, y, w, h, from the cell's top-left) to the background colour and
    write text centred in it, into the tiles of the pieces that show each pixel:
    the topmost piece there (with an opaque background, the topmost with a pixel
    there, so a transparent corner of a piece on top does not take it)."""
    pcs = [p[:4] + (0,) + p[5:] for p in cell_pieces(cell, unit)]   # offsets into raw[k]
    x0 = min(p[0] for p in pcs); y0 = min(p[1] for p in pcs)
    if box == (-1, -1, -1, -1):                  # [all]: the whole cell
        box = (0, 0, max(p[0] + p[2] for p in pcs) - x0, max(p[1] + p[3] for p in pcs) - y0)
    bx, by, bw, bh = box
    def line(t, room):
        ol = bool(ink['outline'])
        q, w = msg_text(t, ink['font'], outline=ol)
        if w > room: q, w = msg_text(t, ink['font'], gap=0, outline=ol)     # one pixel tighter per letter
        if w > room: sys.exit('%r is %d pixels wide; it has %d' % (t, w, room))
        return q, w
    if not text:                                # a box that only clears
        px, ox = {}, bx
    elif '|' in text:
        # two words meeting at the box's middle, so that a word can be one piece
        # several labels share (Sell|Shop, Buy|Shop): the first ends a pixel
        # before the middle, the second starts a pixel after it
        left, right = text.split('|')
        mid = bw // 2
        pl, wl = line(left, mid - 1)
        pr, wr = line(right, bw - mid - 1)
        px = {(x + mid - 1 - wl, y): k for (x, y), k in pl.items()}
        px.update({(x + mid + 1, y): k for (x, y), k in pr.items()})
        ox = bx
    else:
        px, tw = line(text, bw)
        ox = bx + (bw - tw) // 2
    # lines sit on the capitals' height (y 0 is their top), whatever letters they
    # have, so that lines and labels line up; descenders hang below
    top, th = 0, 9                              # 10: outline, 6 rows, shadow, outline; 12: 8 rows, shadow
    oy = by + max(0, (bh - th) // 2) - top      # a descender's outline may run past the box
    # fill: the colour to clear the box to in the top piece, when that is not
    # transparent (the inside of a bubble whose pieces lie under the words')
    bgc = ink.get('fill') or ink['bg']
    colours = {'letter': ink['letter'], 'shadow': ink['shadow'], 'outline': ink['outline'] or bgc, 'bg': bgc}
    glow = {}
    if ink.get('glow'):
        # glow=<hex digits>: the ground by distance from the words, the first
        # digit a pixel off a letter or its outline, the last for the rest
        gl = [int(ch, 16) for ch in ink['glow']]
        ink_px = [q for q, w in px.items() if w != 'bg']
        for yy in range(by, by + bh):
            for xx in range(bx, bx + bw):
                d = min((max(abs(xx - ox - qx), abs(yy - oy - qy)) for qx, qy in ink_px), default=99)
                glow[(xx, yy)] = gl[min(d, len(gl)) - 1]
    used = set()
    for yy in range(by, by + bh):
        for xx in range(bx, bx + bw):
            sx, sy = xx + x0, yy + y0
            for k, pc in enumerate(pcs):
                if pc[0] <= sx < pc[0] + pc[2] and pc[1] <= sy < pc[1] + pc[3]:
                    b, hi = pixel_addr(pc, sx - pc[0], sy - pc[1])
                    r = raw[k]
                    v = get_px(r, b, hi)
                    what = px.get((xx - ox, yy - oy), 'bg')
                    if ink.get('words') and k not in ink['words']:
                        # words=: only those pieces are written; the others stay as they are
                        if what == 'letter': sys.exit('%r: a letter at %d,%d is in none of the word pieces' % (text, xx, yy))
                        break
                    if ink['bg'] and not v and not ink.get('solid'): continue   # solid: holes in the box too
                    if what == 'bg' and ink.get('keep'): break   # keep=1: only the letters are written
                    n = glow[(xx, yy)] if what == 'bg' and glow else colours[what]
                    set_px(r, b, hi, n)
                    used.add(k)
                    if ink.get('clear'):         # pieces under it would show through where it is clear
                        for k2 in range(k + 1, len(pcs)):
                            q = pcs[k2]
                            if q[0] <= sx < q[0] + q[2] and q[1] <= sy < q[1] + q[3]:
                                b2, hi2 = pixel_addr(q, sx - q[0], sy - q[1])
                                r2 = raw[k2]
                                set_px(r2, b2, hi2, 0)
                                used.add(k2)
                    break
            else:                                # no piece shows this pixel: a corner the box
                if ink['bg'] and px.get((xx - ox, yy - oy), 'bg') != 'bg':   # takes in is
                    sys.exit('the box leaves the cell at %d,%d' % (xx, yy))   # fine, a letter not
    lost = [q for q in px if not (bx <= q[0] + ox < bx + bw and by <= q[1] + oy < by + bh)]
    if any(px[q] == 'letter' for q in lost):
        sys.exit('%r: letters fall outside the box' % text)
    return used

def bbox(cell):
    xs = []
    for a0, a1, a2 in cell:
        w, h = OBJ_SIZE[(a0 >> 14, a1 >> 14)]
        x = a1 & 0x1FF; x -= 512 if x >= 256 else 0
        xs.append((x, x + w))
    return min(a for a, _ in xs), max(b for _, b in xs)

# ---------------------------------------------------------------- config

UNITS = {}                                       # sprite -> tile unit, from "unit N"

def load_cfg(path):
    sprites, pals, cur = {}, {}, None
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        s = line.rstrip('\n')
        if not s.strip() or s.lstrip().startswith('#'): continue
        if s.startswith('sprite '):
            p = s.split()
            cur = sprites.setdefault(p[1], {}); style = 'label'; ink = dict(INK); opts = {}
            if len(p) > 3 and p[2] == 'palette': pals[p[1]] = p[3]
            if 'unit' in p: UNITS[p[1]] = int(p[p.index('unit') + 1])   # a name without vNN_
            continue
        if cur is None: sys.exit('%s:%d: a cell before any "sprite" line' % (path, n))
        if s.startswith('ink '):
            ink = dict(INK)
            for kv in s.split()[1:]:
                k, v = kv.split('=')
                if k not in ink: sys.exit('%s:%d: no ink setting %r' % (path, n, k))
                ink[k] = v if k in ('wipe', 'glow') else {int(x) for x in v.split(',')} if k == 'words' else int(v, 0)
            continue
        if s.startswith('centre '):                # centre x y: the text's middle (cell coordinates)
            v = s.split()[1:]
            opts = {k: w for k, w in opts.items() if k != 'centre'}
            if v != ['off']: opts['centre'] = (int(v[0]), int(v[1]))
            continue
        if s.startswith('keepunits '):             # pieces at these tiles stay in the rebuilt cells (or off), [dx]
            v = s.split()[1]
            opts = {k: w for k, w in opts.items() if k != 'keepunits'}
            if v != 'off': opts['keepunits'] = {int(u) for u in v.split(',')}
            opts['keepdx'] = int(s.split()[2]) if len(s.split()) > 2 else 0   # moved this far right
            continue
        if s.startswith('style '):
            style = s.split()[1]
            if style not in STYLES: sys.exit('%s:%d: no style %r' % (path, n, style))
            continue
        num, text = s.split(None, 1)
        text = text.split('  #')[0].rstrip()
        if text.startswith('=['):
            box, text = text[2:].split(']', 1)
            box = (-1, -1, -1, -1) if box == 'all' else tuple(int(v) for v in box.split(','))
            # a cell may have several boxes (a line each): one line per box
            prev = cur.get(int(num))
            # each box is drawn in the ink set before it (a word in another colour);
            # the cell's first ink gives wipe= and pin=
            parts = prev[0] if prev and prev[1] == 'box' else []
            cur[int(num)] = (parts + [(text.strip(), box, ink)], 'box', prev[2] if parts else ink)
            continue
        if text.startswith('@'):                 # a drawing: english/graphics/art/<name>.txt
            cur[int(num)] = ([(text[1:].strip(), None, ink)], 'box', ink)
            continue
        wave = text.startswith('~')
        cur[int(num)] = (text[1:] if wave else text, wave, style, dict(opts))
    return sprites, pals

# ---------------------------------------------------------------- build

def marked_lines(text):
    """'|' starts a line, {N} shows the letters after it with palette row N (hex),
    {} with the cell's own row, ^ lifts the next letter 2 pixels (a hop):
    [[(char, row or None, lift)...] per line]"""
    lines, row, lift = [[]], None, 0
    for m in re.finditer(r'\{([0-9a-fA-F]?)\}|\||\^|.', text):
        t = m.group(0)
        if t == '|': lines.append([])
        elif t == '^': lift = 2
        elif t.startswith('{'): row = int(m.group(1), 16) if m.group(1) else None
        else: lines[-1].append((t, row, lift)); lift = 0
    return lines

def layout(text, font):
    """(char, x of its piece) for every letter, and the label's width with its outline"""
    out, x = [], 1
    for ch in text:
        if ch not in font: sys.exit('labelfont.txt has no %r (in %r)' % (ch, text))
        if ch != ' ': out.append((ch, x - 1))
        x += font[ch]['w'] + 1
    return out, x

def rebuild(knce, knch, edits, font, name):
    d, c = bytearray(knce), bytearray(knch) if knch is not None else None
    bl = blocks(d)
    if len(bl) < 2: sys.exit('%s: no cells block' % name)
    cb, cn = bl[1]
    cells = read_cells(d, cb)
    if knch is None:                             # tiles in the .knce's third block
        if len(bl) < 3: sys.exit('%s: no .knch and no tiles in the .knce' % name)
        tb, tn = bl[2]
        hs, n = struct.unpack_from('<HH', d, tb + 4)
        tstart = tb + 4 + hs - 4
        c, start, unit = bytearray(d[tstart:tstart + n]), 0, 32   # Sprite_WriteOam: 32-byte units
        n0 = n
    else:
        start, n = knch_split(c)
        m = re.match(r'v(\d+)_', os.path.basename(name))
        if not m and name not in UNITS: sys.exit('%s: no vNN_ in the name to give the tile unit (or unit N)' % name)
        unit = UNITS[name] if name in UNITS else int(m.group(1))   # bytes per OAM tile number (see tools/assets.py)
    users = {}
    for i, cell in enumerate(cells):
        for e in cell:
            for u in units_of(e, unit): users.setdefault(u, set()).add(i)
    for i in edits:
        if i >= len(cells): sys.exit('%s: no cell %d' % (name, i))
    inplace = {i: e for i, e in edits.items() if e[1] == 'box'}
    edits = {i: e for i, e in edits.items() if i not in inplace}
    # in-place text: each cell's pieces are edited as copies; a piece another
    # unedited cell also shows stays at its tiles, the others are placed again.
    # pin=1: so does a piece an edited cell shows and leaves as it is (it
    # shows the change: a panel whose words another panel lays its own over)
    pinned, moved = {}, []                       # unit -> bytes; (cell, entry, bytes)
    done, changes = {}, {}                       # cell -> (raw, orig); cell -> units it changes
    grown = set()
    for i, (parts, _, ink) in sorted(inplace.items()):
        if ink.get('grow'):
            # grow=<w>: the cell becomes one row of blank pieces <w> wide from
            # its left edge (32x16s, then a 16x16 and an 8x16), for a longer
            # line; only for tiles in the .knce, which go to VRAM a cell at a
            # time: the room kept there is the largest cell's, so no wider
            if knch is not None: sys.exit('%s: cell %d: grow= needs tiles in the .knce' % (name, i))
            cells[i] = grow_cell(cells[i], ink['grow'])
            if sum(piece_bytes_of(e) for e in cells[i]) > max(sum(piece_bytes_of(e) for e in cl) for j, cl in enumerate(cells) if j not in grown and j != i):
                sys.exit('%s: cell %d: grow=%d is larger than the largest cell' % (name, i, ink['grow']))
            grown.add(i)
            raw = [bytearray(piece_bytes_of(e)) for e in cells[i]]
            orig = [None] * len(raw)
        else:
            raw = [bytearray(c[start + (e[2] & 0x3FF) * unit:start + (e[2] & 0x3FF) * unit + piece_bytes_of(e)])
                   for e in cells[i]]
            orig = [bytes(r) for r in raw]
        if ink.get('wipe'): wipe_cell(raw, cells[i], unit, parts[0][1], ink)
        for text, box, pink in parts:
            try:
                if box is None: paint_art(raw, cells[i], unit, load_art(text), text)
                else: draw_in_cell(raw, cells[i], unit, box, text, pink)
            except SystemExit as err:
                sys.exit('%s: cell %d: %s' % (name, i, err))
        done[i] = (raw, orig, ink.get('pin'))
        changes[i] = {u for k, e in enumerate(cells[i]) if bytes(raw[k]) != orig[k] for u in units_of(e, unit)}
    for i, (raw, orig, pin) in sorted(done.items()):
        for k, e in enumerate(cells[i]):
            if bytes(raw[k]) == orig[k]: continue
            if i in grown:                       # new pieces: their tiles are all new
                moved.append((i, k, bytes(raw[k]))); continue
            t0 = e[2] & 0x3FF
            others = {j for u in units_of(e, unit) for j in users[u]
                      if j not in edits and (j not in inplace or pin and u not in changes[j])}
            if others:
                for j in others:                 # it must show the same piece whole
                    if not any((f[2] & 0x3FF) == t0 and piece_bytes_of(f) == piece_bytes_of(e) for f in cells[j]):
                        sys.exit('%s: cell %d shares part of a piece with cell %d' % (name, i, j))
                if pinned.get(t0, bytes(raw[k])) != bytes(raw[k]):
                    sys.exit('%s: cell %d writes other pixels into a piece cells %s show too' % (name, i, sorted(others)))
                pinned[t0] = bytes(raw[k])
            else:
                moved.append((i, k, bytes(raw[k])))
    keep = set()                                 # units that stay as they are
    for i, cell in enumerate(cells):
        if i in edits:
            for e in cell:
                if (e[2] & 0x3FF) in edits[i][3].get('keepunits', ()): keep.update(units_of(e, unit))
            continue
        for k, e in enumerate(cell):
            if any(m[0] == i and m[1] == k for m in moved): continue
            keep.update(units_of(e, unit))
    for t0, data in pinned.items():
        c[start + t0 * unit:start + t0 * unit + len(data)] = data
    pool = sorted(set(range(n // unit)) - keep)  # freed by moved pieces and rebuilt cells, or unused
    taken = set()
    def alloc(nunits):
        nonlocal n
        for j, u in enumerate(pool):
            run = list(range(u, u + nunits))
            if all(x in pool and x not in taken for x in run):
                taken.update(run); return u
        if knch is None:
            # embedded tiles are copied to VRAM only for the cell on screen (the
            # VRAM reserved is the largest cell's pieces, which keep their sizes),
            # so the tile data may grow
            u = n // unit
            c.extend(bytes(nunits * unit)); n += nunits * unit
            pool.extend(range(u, u + nunits)); taken.update(range(u, u + nunits))
            if u + nunits > 0x400: sys.exit('%s: more than 1024 tile units' % name)
            return u
        return None
    def stay(t0, data):
        # no run free: the piece keeps its own tiles, if those another piece
        # still shows (a blank corner two pieces share) keep their bytes
        run = range(t0, t0 + max(1, (len(data) + unit - 1) // unit))
        for u in run:
            if u in pool and u not in taken: continue
            if u in keep and bytes(c[start + u * unit:start + (u + 1) * unit]) == data[(u - t0) * unit:(u - t0 + 1) * unit]: continue
            return None
        taken.update(u for u in run if u in pool)
        return t0
    def place(stay_first):
        placed = {}
        for i, k, data in sorted(moved, key=lambda m: -len(m[2])):   # largest first: runs stay whole
            if data not in placed:
                t0 = cells[i][k][2] & 0x3FF
                u = stay(t0, data) if stay_first else None
                if u is None: u = alloc(max(1, (len(data) + unit - 1) // unit))
                if u is None: return None, (len(data) + unit - 1) // unit
                placed[data] = u
        return placed, 0
    n_was, pool_was = n, list(pool)
    placed, need = place(False)
    if placed is None:                           # again, each piece first at its own tiles
        taken.clear(); n = n_was; pool[:] = pool_was
        placed, need = place(True)
    if placed is None: sys.exit('%s: no room for a %d-unit piece' % (name, need))
    for i, k, data in moved:
        u = placed[data]
        cells[i][k][2] = (cells[i][k][2] & 0xFC00) | u
    for u in pool:                               # blank what is no longer used, then write
        if u not in set(range(n // unit)) - set(users): c[start + u * unit:start + (u + 1) * unit] = bytes(unit)
    for data, u in placed.items():
        c[start + u * unit:start + u * unit + len(data)] = data
    freed = sorted(u for u in pool if u in users)
    letters = sorted({(e[2], ch) for e in edits.values() for ln in marked_lines(e[0]) for ch, _, _ in ln if ch != ' '})
    k = max(1, 128 // unit)                      # units per 16x16 letter piece, consecutive
    pool, runs = sorted(set(pool) - taken), []
    i = 0
    while i < len(pool):
        if pool[i:i + k] == list(range(pool[i], pool[i] + k)):
            runs.append(pool[i]); i += k
        else:
            i += 1
    if len(letters) > len(runs):
        sys.exit('%s: %d letters but only %d free 16x16 pieces' % (name, len(letters), len(runs)))
    tile = {}
    for (st, ch), u in zip(letters, runs):
        tile[st, ch] = u
        c[start + u * unit:start + u * unit + 128] = piece_bytes(glyph_piece(font[ch], st))
    free = freed
    for i, (text, wave, st, op) in sorted(edits.items()):
        old = cells[i]
        if not old: sys.exit('%s: cell %d is empty' % (name, i))
        x0, x1 = bbox(old)
        ys = [(e[0] & 0xFF) - (256 if e[0] & 0x80 else 0) for e in old]
        y = round(sum(ys) / len(ys))               # the line (the bobbing copy's pieces are +-1 around it)
        a0b = old[0][0] & 0x0C00                   # keep mode bits (semi-transparent / window)
        a2b = old[0][2] & 0xFC00                   # palette row and priority
        lines = marked_lines(text)
        if 'centre' in op: cx, cy = op['centre']
        else:
            cx = (x0 + x1) / 2
            ps = cell_pieces(old, unit)
            cy = (min(p[1] for p in ps) + max(p[1] + p[3] for p in ps)) / 2
        pitch = 16
        top = cy - ((len(lines) - 1) * pitch + 16) / 2
        new = [[e[0], (e[1] & 0xFE00) | ((e[1] + op.get('keepdx', 0)) & 0x1FF), e[2]]
               for e in old if (e[2] & 0x3FF) in op.get('keepunits', ())]   # on top, as before
        for li, line in enumerate(lines):
            pieces, w = layout(''.join(ch for ch, _, _ in line), font)
            rows = [(r, lf) for ch, r, lf in line if ch != ' ']
            left = round(cx - w / 2)
            ly = y if len(lines) == 1 and 'centre' not in op else round(top + li * pitch)
            for k, ((ch, px), (r, lf)) in enumerate(reversed(list(zip(pieces, rows)))):   # right to left, as the originals
                dy = ((1 if k % 2 == 0 else -1) if wave else 0) - lf
                pal = a2b if r is None else (a2b & 0x0FFF) | r << 12
                new.append([a0b | ((ly + dy) & 0xFF), 0x4000 | ((left + px) & 0x1FF), pal | tile[st, ch]])
        cells[i] = new
    blk = write_cells(cells)
    if knch is None:
        tail = d[tstart + n0:]
        d = d[:tstart] + c + tail
        struct.pack_into('<I', d, tb, tstart - tb + len(c))      # the block's size, then its byte count
        struct.pack_into('<H', d, tb + 6, len(c))
        if len(c) > 0xFFFF: sys.exit('%s: tile data over 64 KiB' % name)
        return bytes(d[:cb] + blk + d[cb + cn:]), None, len(letters), len(free)
    d = d[:cb] + blk + d[cb + cn:]
    return bytes(d), bytes(c), len(letters), len(free)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rom_files', nargs='?')
    ap.add_argument('out_files', nargs='?')
    ap.add_argument('--cfg', default=os.path.join(ENG, 'graphics', 'labels.cfg'))
    ap.add_argument('--font', default=os.path.join(ENG, 'graphics', 'labelfont.txt'))
    ap.add_argument('--preview')
    ap.add_argument('--only', help='--preview: just this sprite, every cell (shared pieces show their new words)')
    ap.add_argument('--scale', type=int, default=1, help='--preview: enlarge')
    ap.add_argument('--extract', default=os.path.join(ROOT, 'build', 'extract'))
    a = ap.parse_args()
    font = load_font(a.font)
    cfg, pals = load_cfg(a.cfg)
    if a.preview:
        return preview(a, font, cfg, pals)
    for spr, edits in cfg.items():
        src = lambda ext: (os.path.join(a.out_files, spr + ext) if os.path.exists(os.path.join(a.out_files, spr + ext))
                           else os.path.join(a.rom_files, spr + ext))
        ch = src('.knch')
        knce, knch, nl, nf = rebuild(open(src('.knce'), 'rb').read(),
                                     open(ch, 'rb').read() if os.path.exists(ch) else None, edits, font, spr)
        for ext, data in (('.knce', knce), ('.knch', knch)):
            if data is None: continue
            p = os.path.join(a.out_files, spr + ext)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'wb').write(data)
        print('%s: %d label(s), %d letter pieces in %d freed' % (spr, len(edits), nl, nf))

def learned_palette(assets, base, spr):
    """The colours `make assets` drew the original cells in (the palette the game
    loads at run time, traced by tools/assets.py), read back index by index."""
    from PIL import Image
    d = open(base + '.knce', 'rb').read()
    cells = assets.kn_cells(d, assets.kn_blocks(d))
    if os.path.exists(base + '.knch'):
        ch = open(base + '.knch', 'rb').read(); tiles = ch[knch_split(ch)[0]:]
        unit = UNITS[spr] if spr in UNITS else int(re.match(r'v(\d+)_', os.path.basename(spr)).group(1))
    else:
        tiles, _ = assets.kn_tiles(base + '.knce', d, assets.kn_blocks(d)); unit = 32
    ddir = os.path.join(ROOT, 'build', 'assets', 'verified', 'obj', spr)
    if not os.path.isdir(ddir): ddir = ddir.replace('verified', 'unverified')
    if not os.path.isdir(ddir): sys.exit('%s: run `make assets` first (palette assets)' % spr)
    pal = [(255, 0, 255)] * 256
    fake = [(i, 0, 0) for i in range(256)]
    for i, cell in enumerate(cells):
        f = os.path.join(ddir, 'cell_%03d.png' % i)
        if not os.path.exists(f) or not cell: continue
        idx, _ = assets.draw_cell(cell, tiles, unit, fake)
        real = Image.open(f).convert('RGBA')
        if real.size != idx.size: continue
        for y in range(idx.height):
            for x in range(idx.width):
                r, _, _, al = idx.getpixel((x, y))
                if al: pal[r] = real.getpixel((x, y))[:3]
    return pal

def preview(a, font, cfg, pals):
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from PIL import Image, ImageDraw
    import assets
    files = os.path.join(a.extract, 'files')
    shots = []
    for spr, edits in cfg.items():
        if a.only and a.only != spr: continue
        base = os.path.join(files, spr)
        knch0 = open(base + '.knch', 'rb').read() if os.path.exists(base + '.knch') else None
        knce, knch, _, _ = rebuild(open(base + '.knce', 'rb').read(), knch0, edits, font, spr)
        if spr not in pals: sys.exit('%s: give its palette on the sprite line for --preview' % spr)
        if pals[spr] == 'assets':
            pal = learned_palette(assets, base, spr)
        else:
            pal = assets.read_palette(open(os.path.join(files, pals[spr]), 'rb').read())
        bl = assets.kn_blocks(knce)
        cells = assets.kn_cells(knce, bl)
        if knch is None:
            tiles, _ = assets.kn_tiles(base + '.knce', knce, bl)
        else:
            tiles = knch[knch_split(knch)[0]:]
        for i in (range(len(cells)) if a.only else sorted(edits)):
            m = re.match(r'v(\d+)_', os.path.basename(spr))
            unit = (UNITS.get(spr) or int(m.group(1))) if (m or spr in UNITS) and knch is not None else 32
            im, (x0, y0) = assets.draw_cell(cells[i], tiles, unit, pal)
            if im and a.scale > 1: im = im.resize((im.width * a.scale, im.height * a.scale), Image.NEAREST)
            shots.append(('%s %d' % (os.path.basename(spr), i), im, x0, y0))
    hs = [max(20, im.height + 4 if im else 0) for _, im, _, _ in shots]
    out = Image.new('RGB', (max([260] + [154 + im.width for _, im, _, _ in shots if im]), sum(hs)), (60, 60, 90))
    dr = ImageDraw.Draw(out)
    y = 0
    for (t, im, x0, y0), h in zip(shots, hs):
        dr.text((2, y + 4), t, fill=(255, 255, 255))
        if im: out.paste(im, (150, y + 2), im)
        y += h
    out.save(a.preview)
    print('%s: %d cells' % (a.preview, len(shots)))

if __name__ == '__main__':
    main()
