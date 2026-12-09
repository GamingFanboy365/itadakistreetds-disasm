#!/usr/bin/env python3
"""Words drawn into background tile sets (.icg) and their maps (.isc), English
patch only.

usage: bglabels.py <files dir of the extracted ROM> <out files dir> [--cfg bglabels.cfg]
       bglabels.py --preview out.png [--only <map>] [--scale N]

english/graphics/bglabels.cfg lists, per tile set, every map that uses it and
the boxes to rewrite:

    tiles <icg> palette <icl> [<icl>@<row> ...] [base <n>]
                                   the tile set, its palette (for --preview;
                                   <icl>@<row> loads one more from that row),
                                   and the tile number its first tile has in
                                   the maps (where the game loads it)
    users <isc> <isc> ...          the maps drawn with these tiles (all of them:
                                   a tile none of them names may be reused)
    keep <tile> <a-b> ...          tiles the game's code names itself (never
                                   reused)
    merge                          a tile the same as an earlier one (as it is
                                   or flipped) is named by that one in every
                                   user, so it is free (only for a set whose
                                   tiles the code names only through `keep`)
    follow <isc> ...               users that show the redrawn tiles in
                                   another place or palette (a highlighted
                                   tab): their cells naming a tile that the
                                   rewritten cells all redrew the same way
                                   get those pixels too
    map <isc> <width in tiles>
    ink font=10|12|20|30 letter=N shadow=N bg=N [outline=N] [pal=N] [left=1|right=1]
        [top=1] [wipe=<hex digits> fill=N [soft=<hex> near=<hex>]] [bold=1]
        [gap=N] [halo=N halor=R] [under=1]
                                   (font=20 / 30: big_words, for titles,
                                   gap pixels apart, a halo of colour N
                                   up to R pixels round the outline;
                                   bg=-1 draws over the pixels there;
                                   left / right: against that side, not
                                   centred; top: the letters' top row on the
                                   box's top, the rows under it for
                                   descenders; wipe: those colours in the box
                                   become fill first (fill=-1: the
                                   colour left of them on their row), for
                                   words on a patterned ground;
                                   oval=cx,cy,rx,ry ovalc=N: wiped
                                   pixels inside that ellipse become N,
                                   the rest the row's colour beside them
                                   (other than N); soft: those colours
                                   too, where they touch a colour in near
                                   (the old letters' smoothing, not the
                                   ground's edges); bold: each stroke a
                                   pixel wider)
    =[x,y,w,h] <words>             a box in the map, in pixels: cleared to bg,
                                   the words centred in it
    =[x,y,w,h] @<name>             english/graphics/art/<name>.txt (w x h hex
                                   rows, '.' keeps the pixel) painted over the
                                   box, after the colours in ink wipe=<hex
                                   digits> are turned to bg; pal is given only
                                   to the cells the art inks

A map cell the box touches gets palette row `pal` (the row the original words
were drawn in, when the blank tiles round them use another). The cells' new
pixels become tiles again: a tile that already has those pixels (as it is or
flipped) is named, else the words get a tile of their own, taken first from
the tiles only the rewritten cells named and then from tiles no map names.
The tile set never grows: whatever the game loads after it in VRAM stays
where it is.
"""
import argparse, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.dirname(HERE)
ROOT = os.path.dirname(ENG)
sys.path.insert(0, HERE)
import labels                                   # msg_text: the message fonts

INK = {'font': 10, 'letter': 6, 'shadow': 8, 'bg': 9, 'outline': -1, 'pal': -1, 'left': 0, 'right': 0, 'top': 0, 'wipe': '', 'fill': 0, 'soft': '', 'near': '', 'oval': '', 'ovalc': 0, 'bold': 0, 'gap': -1, 'halo': -1, 'halor': 0, 'under': 0}

def load_cfg(path):
    sets, cur, mp, ink = [], None, None, dict(INK)
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        s = line.split('  #')[0].rstrip()
        if not s.strip() or s.lstrip().startswith('#'): continue
        p = s.split()
        if p[0] == 'tiles':
            cur = {'icg': p[1], 'icl': [], 'base': 0, 'users': [], 'maps': {}, 'keep': set(), 'follow': [], 'merge': False}
            k = 2
            while k < len(p):
                if p[k] == 'palette': cur['icl'].append(p[k + 1]); k += 2
                elif p[k] == 'base': cur['base'] = int(p[k + 1], 0); k += 2
                elif '@' in p[k]: cur['icl'].append(p[k]); k += 1
                else: sys.exit('%s:%d: cannot read %r' % (path, n, p[k]))
            sets.append(cur); mp = None; continue
        if cur is None: sys.exit('%s:%d: no "tiles" line yet' % (path, n))
        if p[0] == 'users':
            cur['users'] += p[1:]; continue
        if p[0] == 'merge':
            cur['merge'] = True; continue
        if p[0] == 'follow':
            cur['follow'] += p[1:]
            cur['users'] += [u for u in p[1:] if u not in cur['users']]; continue
        if p[0] == 'keep':
            for t in p[1:]:                     # a tile or a range a-b
                a, _, b = t.partition('-')
                cur['keep'] |= set(range(int(a, 0), int(b or a, 0) + 1))
            continue
        if p[0] == 'map':
            mp = cur['maps'].setdefault(p[1], {'w': int(p[2]), 'edits': [], 'glyphs': {}})
            if p[1] not in cur['users']: cur['users'].append(p[1])
            continue
        if p[0] == 'glyph':                     # glyph <char|space> x0 x1 y [h]
            if mp is None: sys.exit('%s:%d: glyph before map' % (path, n))
            ch = ' ' if p[1] == 'space' else p[1]
            mp.setdefault('glyphs', {})[ch] = tuple(int(v, 0) for v in p[2:5]) + (int(p[5], 0) if len(p) > 5 else 10,)
            continue
        if p[0] == 'ink':
            ink = dict(INK)
            for kv in p[1:]:
                k, v = kv.split('=')
                if k not in ink: sys.exit('%s:%d: no ink setting %r' % (path, n, k))
                ink[k] = v if k in ('wipe', 'soft', 'near', 'oval') else int(v, 0)
            continue
        m = re.match(r'=\[(\d+),(\d+),(\d+),(\d+)\]\s*(.*)$', s.strip())
        if not m or mp is None: sys.exit('%s:%d: cannot read %r' % (path, n, s))
        mp['edits'].append((tuple(int(m.group(i)) for i in range(1, 5)), m.group(5).strip(), dict(ink)))
    return sets

def cut_words(text, glyphs, at):
    """%<words>: the map's own letters (glyph lines: the letter's columns x0-x1
    on rows y.., its outline the columns either side), set side by side
    sharing an outline column; a space is one blank column between outlines"""
    out, x = {}, 0
    for ch in text:
        if ch == ' ': x += 2; continue
        if ch not in glyphs: sys.exit('no glyph %r (in %r)' % (ch, text))
        x0, x1, y0, h = glyphs[ch]
        for dx in range(x1 - x0 + 3):
            for dy in range(h):
                c = at(x0 - 1 + dx, y0 + dy)
                if c and (x + dx, dy) not in out or c not in (0, 3) and out.get((x + dx, dy)) == 3:
                    out[(x + dx, dy)] = c
        x += x1 - x0 + 2
    return out, x + 1

def load_art(name):
    """english/graphics/art/<name>.txt as rows of palette indices; '.' (None)
    keeps the map's pixel."""
    rows = [l.rstrip('\n') for l in open(os.path.join(ENG, 'graphics', 'art', name + '.txt'), encoding='utf-8')
            if l.strip() and not l.startswith('#')]
    return [[None if ch == '.' else int(ch, 16) for ch in r] for r in rows]

def read_map(files, name, base=0):
    """the map's entries with the tile numbers counted from the set's first
    tile (base), modulo 1024: a tile below it comes out past the set's end"""
    d = open(os.path.join(files, name), 'rb').read()
    return [shift(v, -base) for v in struct.unpack('<%dH' % (len(d) // 2), d)]

def shift(v, n):
    return v & ~0x3FF | (v + n) & 0x3FF

def tile_px(tiles, t):
    """64 palette indices, row by row."""
    b = tiles[t * 32:t * 32 + 32]
    return [b[i // 2] >> 4 if i & 1 else b[i // 2] & 15 for i in range(64)]

def px_bytes(px):
    return bytes(px[i] | px[i + 1] << 4 for i in range(0, 64, 2))

def flip(px, h, v):
    return [px[(7 - y if v else y) * 8 + (7 - x if h else x)] for y in range(8) for x in range(8)]

def words(text, ink, room=999, gap=1):
    """{(x, y): colour}, width: letters and shadow (and the outline if the ink
    has one); one pixel tighter a letter if it is wider than the room."""
    if ink['font'] in (20, 30): return big_words(text, ink, room)
    q, w = labels.msg_text(text, ink['font'], gap=gap + ink['bold'], outline=ink['outline'] >= 0 or ink['font'] == 10)
    out = {}
    for (x, y), k in q.items():
        if k == 'outline':
            if ink['outline'] < 0: continue
            out[(x, y)] = ink['outline']
        else:
            out[(x, y)] = ink[k]
    if ink['bold']:
        # each stroke a pixel wider to the right, unless that would close a
        # one-pixel gap (m, w); the outline and shadow drawn again round it
        thin = {p for p, k in q.items() if k == 'letter'}
        L = thin | {(x + 1, y) for x, y in thin if (x + 2, y) not in thin}
        out = {}
        for x, y in L:
            if (x + 1, y + 1) not in L: out[(x + 1, y + 1)] = ink['shadow']
        if ink['outline'] >= 0:
            for x, y in L:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        if (x + dx, y + dy) not in L: out[(x + dx, y + dy)] = ink['outline']
        for p in L: out[p] = ink['letter']
    if not out: return {}, 0
    x0 = min(x for x, _ in out); x1 = max(x for x, _ in out)
    if x1 - x0 + 1 > room and gap: return words(text, ink, room, 0)
    return {(x - x0, y): c for (x, y), c in out.items()}, x1 - x0 + 1

def big_words(text, ink, room):
    """font=20 or 30: the menu labels' bold letters (graphics/labelfont.txt),
    doubled or tripled, with a one-pixel outline; the strokes' right and
    bottom pixels in the shadow colour. gap: pixels between letters (default
    one font pixel); halo=N halor=R: a ground of colour N up to R pixels
    round the outline, as on the lobby's error title"""
    if 'label' not in FONTS:
        FONTS['label'] = labels.load_font(os.path.join(ENG, 'graphics', 'labelfont.txt'))
    font, L, x, s = FONTS['label'], set(), 0, ink['font'] // 10
    gap = ink['gap'] if ink['gap'] >= 0 else s
    for ch in text:
        if ch not in font: sys.exit('labelfont.txt has no %r (in %r)' % (ch, text))
        L |= {(x + s * xx + i, s * y + j) for y, row in enumerate(font[ch]['rows']) for xx, c in enumerate(row)
              if c == '#' for i in range(s) for j in range(s)}
        x += s * font[ch]['w'] + gap
    out = {(a + dx, b + dy): ink['outline'] for a, b in L for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    if ink['halo'] >= 0:
        r = ink['halor']; edge = list(out)
        for a, b in edge:
            for dx in range(-r, r + 1):
                for dy in range(-r, r + 1):
                    if dx * dx + dy * dy <= r * r + r and (a + dx, b + dy) not in out:
                        out[(a + dx, b + dy)] = -2
        out = {p: (ink['halo'] if c == -2 else c) for p, c in out.items()}
    for a, b in L:
        out[(a, b)] = ink['shadow'] if (a + 1, b) not in L or (a, b + 1) not in L else ink['letter']
    x0 = min(a for a, _ in out); x1 = max(a for a, _ in out); y0 = min(b for _, b in out)
    return {(a - x0, b - y0): c for (a, b), c in out.items()}, x1 - x0 + 1

FONTS = {}

def rebuild(files, tset, only=None):
    tiles = bytearray(open(os.path.join(files, tset['icg']), 'rb').read())
    ntiles = len(tiles) // 32
    maps = {}
    for u in tset['users']:
        maps[u] = read_map(files, u, tset['base'])
    merged = set()
    if tset['merge']:                           # a tile the same as an earlier one (flipped or
        first = {}                              # not) is named by that one instead, and is free
        named = {v & 0x3FF for e in maps.values() for v in e} | tset['keep']
        for t in range(ntiles):
            if t not in named: continue
            px = tile_px(tiles, t)
            hit = None if t in tset['keep'] else next(((t0, h, v) for h in (0, 1) for v in (0, 1)
                                                       for t0 in [first.get(bytes(flip(px, h, v)))] if t0 is not None), None)
            if hit is None: first.setdefault(bytes(px), t); continue
            t0, h, v = hit                      # px is t0's pixels flipped by h, v
            for u, e in maps.items():
                for i, x in enumerate(e):
                    if x & 0x3FF == t:
                        e[i] = x & 0xF000 | t0 | ((x >> 10 & 1) ^ h) << 10 | ((x >> 11 & 1) ^ v) << 11
                        merged.add(u)
    refs = {}                                   # tile -> {(map, index)}
    for u, e in maps.items():
        for i, v in enumerate(e): refs.setdefault(v & 0x3FF, set()).add((u, i))
    for t in tset['keep']: refs.setdefault(t, set()).add(('code', t))   # named by the game's code
    new = {}                                    # (map, index) -> (pixels, palette)
    for name, mp in tset['maps'].items():
        e, W = maps[name], mp['w']
        H = len(e) // W
        for (bx, by, bw, bh), text, ink in mp['edits']:
            if bx + bw > W * 8 or by + bh > H * 8: sys.exit('%s: box %r leaves the %dx%d map' % (name, (bx, by, bw, bh), W, H))
            cells, orig_pal = {}, {}
            for ty in range(by // 8, (by + bh - 1) // 8 + 1):
                for tx in range(bx // 8, (bx + bw - 1) // 8 + 1):
                    i = ty * W + tx
                    if (name, i) in new: px, pal = new[(name, i)]; px = list(px)
                    else:
                        v = e[i]
                        if not 0 <= (v & 0x3FF) < ntiles: sys.exit('%s: cell %d names tile %d, not one of %s' % (name, i, shift(v, tset['base']) & 0x3FF, tset['icg']))
                        px = flip(tile_px(tiles, v & 0x3FF), v >> 10 & 1, v >> 11 & 1); pal = v >> 12
                    orig_pal[(tx, ty)] = pal
                    cells[(tx, ty)] = [px, ink['pal'] if ink['pal'] >= 0 else pal]
            if text.startswith('@'):
                art = load_art(text[1:])
                if len(art) != bh or any(len(r) != bw for r in art):
                    sys.exit('%s: art %s is not %dx%d' % (name, text, bw, bh))
                wipe = {int(c, 16) for c in ink['wipe']}
                inked = set()
                for yy in range(bh):
                    for xx in range(bw):
                        X, Y = bx + xx, by + yy
                        cell = cells[(X // 8, Y // 8)][0]; k = (Y % 8) * 8 + X % 8
                        if cell[k] in wipe: cell[k] = ink['bg']
                        if art[yy][xx] is not None:
                            cell[k] = art[yy][xx]
                            if art[yy][xx] != ink['bg']: inked.add((X // 8, Y // 8))
                for c, v in cells.items():
                    if ink['pal'] >= 0: v[1] = ink['pal'] if c in inked else orig_pal[c]
                    new[(name, c[1] * W + c[0])] = tuple(v)
                continue
            if text.startswith('%'):
                def at0(xx, yy, e=e, W=W):
                    v = e[(yy // 8) * W + xx // 8]
                    return flip(tile_px(tiles, v & 0x3FF), v >> 10 & 1, v >> 11 & 1)[(yy % 8) * 8 + xx % 8]
                q, tw = cut_words(text[1:], mp['glyphs'], at0)
            else:
                q, tw = words(text, ink, bw) if text else ({}, 0)
            if tw > bw: sys.exit('%s: %r is %d pixels wide; the box has %d' % (name, text, tw, bw))
            if ink['under'] and q:                     # the staff roll's company names
                xs = [x for x, _ in q]; uy = max(y for _, y in q) + 2
                for x in range(min(xs) - 1, max(xs) + 2): q[(x, uy)] = ink['letter']
            ox = bx if ink['left'] else bx + bw - tw if ink['right'] else bx + (bw - tw) // 2
            th = 7 if ink['font'] == 10 else 9      # 6 rows and the shadow / 8 rows and the shadow
            if text.startswith('%'): th = max(g[3] for g in mp['glyphs'].values())
            if ink['outline'] >= 0: th += 2
            if ink['font'] in (20, 30):                 # 10 rows doubled or tripled, the outline
                th = ink['font'] + 2 + 2 * max(ink['halo'] >= 0 and ink['halor'], 0)   # and the halo
            top = min([y for _, y in q] + [0])
            oy = by + (0 if ink['top'] else max(0, (bh - th) // 2)) - top
            wipe = {int(c, 16) for c in ink['wipe']}
            soft = {int(c, 16) for c in ink['soft']}; near = {int(c, 16) for c in ink['near']}
            at = lambda xx, yy: cells[(xx // 8, yy // 8)][0][(yy % 8) * 8 + xx % 8] \
                if bx <= xx < bx + bw and by <= yy < by + bh else -1
            smooth = {(xx, yy) for yy in range(by, by + bh) for xx in range(bx, bx + bw)       # judged before any
                      if at(xx, yy) in soft and any(at(xx + dx, yy + dy) in near            # pixel changes
                                                    for dx in (-1, 0, 1) for dy in (-1, 0, 1))}
            gone = {(xx, yy) for yy in range(by, by + bh) for xx in range(bx, bx + bw)
                    if at(xx, yy) in wipe or (xx, yy) in smooth}
            ground = {}                                 # fill=-1: the row's colour beside them,
            pal_at = lambda xx, yy: cells[(xx // 8, yy // 8)][1]   # from a cell of the same palette
            for xx, yy in gone:
                for d in [d for k in range(1, bw) for d in (-k, k)]:
                    c = at(xx + d, yy)
                    if c >= 0 and (xx + d, yy) not in gone and not (ink['oval'] and c == ink['ovalc']) \
                            and pal_at(xx + d, yy) == pal_at(xx, yy):
                        ground[(xx, yy)] = c; break
            if ink['oval']: ocx, ocy, orx, ory = map(float, ink['oval'].split(','))
            for yy in range(by, by + bh):
                for xx in range(bx, bx + bw):
                    cell = cells[(xx // 8, yy // 8)][0]; k = (yy % 8) * 8 + xx % 8
                    if (xx, yy) in gone:                      # the old letters off a patterned ground
                        if ink['oval'] and ((xx + .5 - ocx) / orx) ** 2 + ((yy + .5 - ocy) / ory) ** 2 <= 1:
                            cell[k] = ink['ovalc']            # the spot under them, an ellipse
                        else:
                            cell[k] = ink['fill'] if ink['fill'] >= 0 else ground.get((xx, yy), ink['bg'])
                    c = q.get((xx - ox, yy - oy), ink['bg'])
                    if c >= 0: cells[(xx // 8, yy // 8)][0][(yy % 8) * 8 + xx % 8] = c
            lost = [p for p in q if not (bx <= p[0] + ox < bx + bw and by <= p[1] + oy < by + bh) and q[p] == ink['letter']]
            if lost: sys.exit('%s: %r: letters fall outside the box' % (name, text))
            for (tx, ty), (px, pal) in cells.items(): new[(name, ty * W + tx)] = (px, pal)
    # followers: a tile every rewritten cell redrew the same way, and that no
    # other cell of the rewritten maps names, is redrawn where they name it
    redrawn = {}
    for (name, i), (px, pal) in new.items():
        v = maps[name][i]
        redrawn.setdefault(v & 0x3FF, set()).add(bytes(flip(px, v >> 10 & 1, v >> 11 & 1)))
    for u in tset['follow']:
        for i, v in enumerate(maps[u]):
            t = v & 0x3FF; got = redrawn.get(t)
            if not got or len(got) > 1 or (u, i) in new: continue
            if any(m in tset['maps'] and (m, j) not in new for m, j in refs[t]): continue
            new[(u, i)] = (flip(list(next(iter(got))), v >> 10 & 1, v >> 11 & 1), v >> 12)
    # tiles only rewritten cells name are free; then tiles no map names
    changed = set(new)
    freed = sorted(t for t, r in refs.items() if r <= changed and t < ntiles)
    unnamed = sorted((t for t in range(ntiles) if t not in refs), key=lambda t: (any(tiles[t * 32:t * 32 + 32]), t))   # blank ones first
    keep = {t for t in refs if t not in freed}
    known = {}                                  # pixels -> (tile, h, v) among tiles that stay
    for t in sorted(keep):
        if t >= ntiles: continue
        base = tile_px(tiles, t)
        for h in (0, 1):
            for v in (0, 1):
                known.setdefault(bytes(flip(base, h, v)), (t, h, v))
    pool = freed + unnamed
    need = len({bytes(px) for px, _ in new.values()} - set(known))
    if need > len(pool):
        sys.exit('%s: the words need %d tiles of their own; %d are free (%d only the rewritten cells name, %d no map names)'
                 % (tset['icg'], need, len(pool), len(freed), len(unnamed)))
    used_unnamed = 0
    for (name, i), (px, pal) in sorted(new.items()):
        key = bytes(px)
        if key not in known:
            if not pool: sys.exit('%s: no free tile left for the words (%d rewritten cells)' % (tset['icg'], len(new)))
            t = pool.pop(0)
            if t in unnamed: used_unnamed += 1
            tiles[t * 32:t * 32 + 32] = px_bytes(px)
            known[key] = (t, 0, 0)
        t, h, v = known[key]
        maps[name][i] = t | h << 10 | v << 11 | pal << 12
    for t in pool:
        if t in freed: tiles[t * 32:t * 32 + 32] = bytes(32)
    out = list(tset['maps']) + tset['follow'] + sorted(merged)
    return tiles, {n: [shift(v, tset['base']) for v in maps[n]] for n in out}, len(freed), used_unnamed

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rom_files', nargs='?')
    ap.add_argument('out_files', nargs='?')
    ap.add_argument('--cfg', default=os.path.join(ENG, 'graphics', 'bglabels.cfg'))
    ap.add_argument('--extract', default=os.path.join(ROOT, 'build', 'extract'))
    ap.add_argument('--preview')
    ap.add_argument('--only')
    ap.add_argument('--scale', type=int, default=2)
    a = ap.parse_args()
    sets = load_cfg(a.cfg)
    if a.preview:
        return preview(a, sets)
    for tset in sets:
        tiles, maps, nf, nu = rebuild(a.rom_files, tset)
        for path, data in [(tset['icg'], bytes(tiles))] + [(n, struct.pack('<%dH' % len(e), *e)) for n, e in maps.items()]:
            p = os.path.join(a.out_files, path)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'wb').write(data)
        print('%s: %d map(s), %d tiles freed, %d unnamed tiles taken' % (tset['icg'], len(maps), nf, nu))

def preview(a, sets):
    sys.path.insert(0, os.path.join(ROOT, 'tools'))
    import assets
    from PIL import Image, ImageDraw
    files = os.path.join(a.extract, 'files')
    shots = []
    for tset in sets:
        if a.only and a.only not in tset['maps']: continue
        tiles, maps, _, _ = rebuild(files, tset)
        raw = bytearray(512)
        for spec in tset['icl']:
            f, _, row = spec.partition('@'); d = open(os.path.join(files, f), 'rb').read()
            o = int(row) * 32 if row else 0; raw[o:o + len(d)] = d
        pal = assets.read_palette(bytes(raw))
        for n, e in maps.items():
            if a.only and a.only != n: continue
            W = tset['maps'][n]['w']
            for t, ee in (('before', None), ('after', [shift(v, -tset['base']) for v in e])):
                if ee is None:
                    ee = read_map(files, n, tset['base'])
                    tl = open(os.path.join(files, tset['icg']), 'rb').read()
                else: tl = bytes(tiles)
                im = assets.draw_map(ee, W, len(ee) // W, tl, pal, 4)
                im = im.resize((im.width * a.scale, im.height * a.scale), Image.NEAREST)
                shots.append(('%s (%s)' % (os.path.basename(n), t), im))
    W = max(im.width for _, im in shots) + 4
    out = Image.new('RGB', (W, sum(im.height + 16 for _, im in shots)), (40, 40, 40))
    dr = ImageDraw.Draw(out); y = 0
    for t, im in shots:
        dr.text((2, y + 2), t, fill=(255, 255, 255)); out.paste(im, (2, y + 14), im); y += im.height + 16
    out.save(a.preview)
    print('%s: %d maps' % (a.preview, len(shots)))

if __name__ == '__main__':
    main()
