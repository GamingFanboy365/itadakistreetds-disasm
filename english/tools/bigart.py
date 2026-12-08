#!/usr/bin/env python3
"""Draw a logo's words as an art file (english/graphics/art/<name>.txt) for
labels.py's "<cell> @<name>": labelfont.txt's letters scaled up, then rings
of colour around them by distance, as the original logos are drawn.

usage: bigart.py <name> <width> <height> <sx> <sy> <text> <face> <rings> [extrude=<hex>] [diag=<lo><hi>] [gap=<px>]
  face:    palette indices (hex) of the letters' inside from the top of a capital
           to the baseline, stretched over its height ("3321cc123")
  rings:   indices (hex) of the rings around the letters, one per pixel of
           distance ("b" + "cc" + "def": a red edge, a white halo, a dark edge)
  extrude: the letters' side, drawn 1, 2, ... pixels down and right of them, in
           these indices (a 3-D block, as the gold logos)
  diag:    the face rises from index lo to hi from the top left to the bottom
           right (a logo whose shine is the palette turning round: the light
           runs over the words)
  gap:     pixels between the letters (default: the font's one, scaled)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import labels as L

def draw(text, W, H, sx, sy, face, rings, font, extrude='', diag='', gap=None):
    pieces, w = L.layout(text, font)
    m = set()
    x = 0
    for ch in text:
        gl = font[ch]
        for gy, row in enumerate(gl['rows']):
            for gx, c in enumerate(row):
                if c == '#':
                    for a in range(sx):
                        for b in range(sy): m.add((x + gx * sx + a, gy * sy + b))
        x += gl['w'] * sx + (sx if gap is None else gap)
    tw = x - (sx if gap is None else gap); th = 10 * sy                       # a capital's height: rows 0-9
    if any(y >= 10 * sy for _, y in m): th = max(y for _, y in m) + 1
    ox = (W - tw) // 2; oy = min((H - 10 * sy) // 2, H - th - len(rings) - len(extrude) - 1)   # a descender: up to fit
    art = [[0] * W for _ in range(H)]
    for (px, py) in m:
        X, Y = px + ox, py + oy
        if not (0 <= X < W and 0 <= Y < H): sys.exit('%r does not fit %dx%d' % (text, W, H))
        art[Y][X] = int(face[min(len(face) - 1, py * len(face) // (10 * sy))], 16)
    if diag:
        lo, hi = int(diag[0], 16), int(diag[1], 16)
        span = tw + 10 * sy
        for (px, py) in m:
            art[py + oy][px + ox] = lo + min(hi - lo, (px + py) * (hi - lo + 1) // span)
    pts = [(px + ox, py + oy) for px, py in m]
    for k, ch in enumerate(extrude, 1):
        for (px, py) in m:
            X, Y = px + ox + k, py + oy + k
            if (px + k, py + k) not in m and not art[Y][X]:
                art[Y][X] = int(ch, 16)
    if extrude:
        pts = [(X, Y) for Y in range(H) for X in range(W) if art[Y][X]]
    for Y in range(H):
        for X in range(W):
            if art[Y][X]: continue
            d = min((max(abs(X - a), abs(Y - b)) for a, b in pts if abs(X - a) <= len(rings) and abs(Y - b) <= len(rings)), default=99)
            if d <= len(rings): art[Y][X] = int(rings[d - 1], 16)
    for Y in (0, H - 1):
        if any(art[Y]): sys.exit('%r: the rings reach the edge of the cell' % text)
    return art

def main():
    a = sys.argv[1:]
    name, W, H, sx, sy, text, face, rings = a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4]), a[5], a[6], a[7]
    kw = dict(v.split('=', 1) for v in a[8:])
    font = L.load_font(os.path.join(ENG, 'graphics', 'labelfont.txt'))
    art = draw(text, W, H, sx, sy, face, rings, font, kw.get('extrude', ''), kw.get('diag', ''),
               int(kw['gap']) if 'gap' in kw else None)
    out = os.path.join(ENG, 'graphics', 'art', name + '.txt')
    with open(out, 'w', encoding='utf-8') as f:
        f.write('# "%s", drawn by english/tools/bigart.py %s\n' % (text, ' '.join('"%s"' % v if ' ' in v else v for v in a)))
        for r in art: f.write(''.join('.' if v == 0 else '%x' % v for v in r) + '\n')
    print(out)

if __name__ == '__main__':
    main()
