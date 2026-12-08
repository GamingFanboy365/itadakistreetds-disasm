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
"<cell> =[x,y,w,h] <text>" instead writes the text, in the message font's
letters, into the cell's own pixels: the box (from the cell's top-left) is
cleared to the background and the text centred in it (a balloon's words).
A new cell is centred where the old one was, on the same line, with the
first entry's palette row and priority.  The pieces only the rebuilt cells
used are freed; the letters go to freed tiles, so the tile file keeps its
size and every other cell keeps its tiles (an error if they do not fit).
"""
import argparse, os, struct, sys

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

# text written into a cell's own pixels ("<cell> =[x,y,w,h] <text>"): the
# message font's letters and shadow, and the colour the box is cleared to
INPLACE = {
    # the bottom-screen balloon (下画面で状況を見られるよ!): navy, blue-grey shadow, white
    'label': {'letter': 0x3, 'shadow': 0x2, 'bg': 0x1},
}
MSGFONT = None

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

def load_msgfont(path):
    """english/font/latin12.txt: rows of '#' (letter), 'o' (shadow drawn by hand), '.'"""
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
        if v['w'] is None: v['w'] = max(len(r) for r in v['rows']) + 1     # + the shadow column
    return g

def msg_text(text, mfont):
    """{(x, y): 'letter' | 'shadow'} of a line in the message font's look (a gap after each glyph)"""
    px, x = {}, 0
    for ch in text:
        if ch not in mfont: sys.exit('latin12.txt has no %r (in %r)' % (ch, text))
        gl = mfont[ch]
        hand = any('o' in r for r in gl['rows'])
        for y, r in enumerate(gl['rows']):
            for xx, c in enumerate(r):
                if c == '#': px[x + xx, y] = 'letter'
                elif c == 'o': px[x + xx, y] = 'shadow'
        if not hand:
            for y, r in enumerate(gl['rows']):
                for xx, c in enumerate(r):
                    if c == '#' and px.get((x + xx + 1, y + 1)) != 'letter': px[x + xx + 1, y + 1] = 'shadow'
        x += gl['w'] + 1
    return px, x - 1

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

def cell_pieces(cell, unit):
    """(x, y, w, h, byte offset of the tiles, hflip, vflip) of each 4bpp piece, top first"""
    out = []
    for a0, a1, a2 in cell:
        if a0 & 0x2100: sys.exit('8bpp or affine piece: not supported')
        w, h = OBJ_SIZE[(a0 >> 14, a1 >> 14)]
        y = a0 & 0xFF; y -= 256 if y >= 128 else 0
        x = a1 & 0x1FF; x -= 512 if x >= 256 else 0
        out.append((x, y, w, h, (a2 & 0x3FF) * unit, bool(a1 & 0x1000), bool(a1 & 0x2000)))
    return out

def pixel_addr(pc, sx, sy):
    """(byte, high nibble?) of the pixel at (sx, sy) inside piece pc"""
    x, y, w, h, off, hf, vf = pc
    if hf: sx = w - 1 - sx
    if vf: sy = h - 1 - sy
    t = (sy // 8) * (w // 8) + sx // 8
    k = (sy % 8) * 8 + sx % 8
    return off + t * 32 + k // 2, k & 1

def draw_in_cell(c, start, cell, unit, box, text, mfont, colours):
    """Clear box (x, y, w, h, from the cell's top-left) to the background colour and
    write text centred in it, into the tiles of the pieces that show each pixel."""
    pcs = cell_pieces(cell, unit)
    x0 = min(p[0] for p in pcs); y0 = min(p[1] for p in pcs)
    bx, by, bw, bh = box
    px, tw = msg_text(text, mfont)
    if tw > bw: sys.exit('%r is %d pixels wide; the box has %d' % (text, tw, bw))
    th = max(y for _, y in px) + 1
    ox, oy = bx + (bw - tw) // 2, by + (bh - th) // 2
    for yy in range(by, by + bh):
        for xx in range(bx, bx + bw):
            sx, sy = xx + x0, yy + y0
            for pc in pcs:                       # the topmost piece with a pixel there
                if pc[0] <= sx < pc[0] + pc[2] and pc[1] <= sy < pc[1] + pc[3]:
                    b, hi = pixel_addr(pc, sx - pc[0], sy - pc[1])
                    v = c[start + b] >> 4 if hi else c[start + b] & 15
                    if not v: continue
                    kind = px.get((xx - ox, yy - oy), 'bg')
                    n = colours[kind]
                    c[start + b] = (c[start + b] & 0x0F) | n << 4 if hi else (c[start + b] & 0xF0) | n
                    break
            else:
                sys.exit('the box leaves the cell at %d,%d' % (xx, yy))

def bbox(cell):
    xs = []
    for a0, a1, a2 in cell:
        w, h = OBJ_SIZE[(a0 >> 14, a1 >> 14)]
        x = a1 & 0x1FF; x -= 512 if x >= 256 else 0
        xs.append((x, x + w))
    return min(a for a, _ in xs), max(b for _, b in xs)

# ---------------------------------------------------------------- config

def load_cfg(path):
    sprites, pals, cur = {}, {}, None
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        s = line.rstrip('\n')
        if not s.strip() or s.lstrip().startswith('#'): continue
        if s.startswith('sprite '):
            p = s.split()
            cur = sprites.setdefault(p[1], {}); style = 'label'
            if len(p) > 3 and p[2] == 'palette': pals[p[1]] = p[3]
            continue
        if cur is None: sys.exit('%s:%d: a cell before any "sprite" line' % (path, n))
        if s.startswith('style '):
            style = s.split()[1]
            if style not in STYLES: sys.exit('%s:%d: no style %r' % (path, n, style))
            continue
        num, text = s.split(None, 1)
        text = text.split('  #')[0].rstrip()
        if text.startswith('=['):
            box, text = text[2:].split(']', 1)
            cur[int(num)] = (text.strip(), tuple(int(v) for v in box.split(',')), style)
            continue
        wave = text.startswith('~')
        cur[int(num)] = (text[1:] if wave else text, wave, style)
    return sprites, pals

# ---------------------------------------------------------------- build

def layout(text, font):
    """(char, x of its piece) for every letter, and the label's width with its outline"""
    out, x = [], 1
    for ch in text:
        if ch not in font: sys.exit('labelfont.txt has no %r (in %r)' % (ch, text))
        if ch != ' ': out.append((ch, x - 1))
        x += font[ch]['w'] + 1
    return out, x

def rebuild(knce, knch, edits, font, name):
    d, c = bytearray(knce), bytearray(knch)
    bl = blocks(d)
    if len(bl) < 2: sys.exit('%s: no cells block' % name)
    cb, cn = bl[1]
    cells = read_cells(d, cb)
    start, n = knch_split(c)
    unit = 128
    users = {}
    for i, cell in enumerate(cells):
        for e in cell:
            for u in units_of(e, unit): users.setdefault(u, set()).add(i)
    for i in edits:
        if i >= len(cells): sys.exit('%s: no cell %d' % (name, i))
    inplace = {i: e for i, e in edits.items() if isinstance(e[1], tuple)}
    edits = {i: e for i, e in edits.items() if i not in inplace}
    for i, (text, box, st) in sorted(inplace.items()):
        for e in cells[i]:                       # its tiles must be its own (or a copy's that is drawn the same)
            for u in units_of(e, unit):
                others = users[u] - set(inplace)
                if others: sys.exit('%s: cell %d shares tiles with cell %d' % (name, i, min(others)))
        draw_in_cell(c, start, cells[i], unit, box, text, MSGFONT, INPLACE[st])
    free = sorted(u for u, s in users.items() if s <= set(edits))
    free += sorted(set(range(n // unit)) - set(users))          # tiles no cell uses
    letters = sorted({(st, ch) for t, _, st in edits.values() for ch in t if ch != ' '})
    if len(letters) > len(free):
        sys.exit('%s: %d letters but only %d free 16x16 pieces' % (name, len(letters), len(free)))
    for u in free:                                               # blank what was freed
        c[start + u * unit:start + (u + 1) * unit] = bytes(unit)
    tile = {}
    for (st, ch), u in zip(letters, free):
        tile[st, ch] = u
        c[start + u * unit:start + (u + 1) * unit] = piece_bytes(glyph_piece(font[ch], st))
    for i, (text, wave, st) in sorted(edits.items()):
        old = cells[i]
        if not old: sys.exit('%s: cell %d is empty' % (name, i))
        x0, x1 = bbox(old)
        ys = [(e[0] & 0xFF) - (256 if e[0] & 0x80 else 0) for e in old]
        y = round(sum(ys) / len(ys))               # the line (the bobbing copy's pieces are +-1 around it)
        a0b = old[0][0] & 0x0C00                   # keep mode bits (semi-transparent / window)
        a2b = old[0][2] & 0xFC00                   # palette row and priority
        pieces, w = layout(text, font)
        left = round((x0 + x1) / 2 - w / 2)
        new = []
        for k, (ch, px) in enumerate(reversed(pieces)):    # right to left, as the originals
            dy = (1 if k % 2 == 0 else -1) if wave else 0
            new.append([a0b | ((y + dy) & 0xFF), 0x4000 | ((left + px) & 0x1FF), a2b | tile[st, ch]])
        cells[i] = new
    blk = write_cells(cells)
    d = d[:cb] + blk + d[cb + cn:]
    return bytes(d), bytes(c), len(letters), len(free)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rom_files', nargs='?')
    ap.add_argument('out_files', nargs='?')
    ap.add_argument('--cfg', default=os.path.join(ENG, 'graphics', 'labels.cfg'))
    ap.add_argument('--font', default=os.path.join(ENG, 'graphics', 'labelfont.txt'))
    ap.add_argument('--preview')
    ap.add_argument('--extract', default=os.path.join(ROOT, 'build', 'extract'))
    a = ap.parse_args()
    global MSGFONT
    font = load_font(a.font)
    MSGFONT = load_msgfont(os.path.join(ENG, 'font', 'latin12.txt'))
    cfg, pals = load_cfg(a.cfg)
    if a.preview:
        return preview(a, font, cfg, pals)
    for spr, edits in cfg.items():
        src = lambda ext: (os.path.join(a.out_files, spr + ext) if os.path.exists(os.path.join(a.out_files, spr + ext))
                           else os.path.join(a.rom_files, spr + ext))
        knce, knch, nl, nf = rebuild(open(src('.knce'), 'rb').read(), open(src('.knch'), 'rb').read(),
                                     edits, font, spr)
        for ext, data in (('.knce', knce), ('.knch', knch)):
            p = os.path.join(a.out_files, spr + ext)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'wb').write(data)
        print('%s: %d label(s), %d letter pieces in %d freed' % (spr, len(edits), nl, nf))

def preview(a, font, cfg, pals):
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    from PIL import Image, ImageDraw
    import assets
    files = os.path.join(a.extract, 'files')
    shots = []
    for spr, edits in cfg.items():
        base = os.path.join(files, spr)
        knce, knch, _, _ = rebuild(open(base + '.knce', 'rb').read(), open(base + '.knch', 'rb').read(),
                                   edits, font, spr)
        if spr not in pals: sys.exit('%s: give its palette on the sprite line for --preview' % spr)
        pal = assets.read_palette(open(os.path.join(files, pals[spr]), 'rb').read())
        bl = assets.kn_blocks(knce)
        cells = assets.kn_cells(knce, bl)
        tiles = knch[knch_split(knch)[0]:]
        for i in sorted(edits):
            im, (x0, y0) = assets.draw_cell(cells[i], tiles, 128, pal)
            shots.append(('%s %d' % (os.path.basename(spr), i), im, x0, y0))
    out = Image.new('RGB', (260, 20 * len(shots)), (60, 60, 90))
    dr = ImageDraw.Draw(out)
    for k, (t, im, x0, y0) in enumerate(shots):
        dr.text((2, 20 * k + 4), t, fill=(255, 255, 255))
        if im: out.paste(im, (130 + x0, 20 * k + 2 + y0), im)
    out.save(a.preview)
    print('%s: %d cells' % (a.preview, len(shots)))

if __name__ == '__main__':
    main()
