#!/usr/bin/env python3
"""Draw the title logo's words (Other_scene/title/v128_title_obj_00, one 8bpp
cell) as english/graphics/art/title_logo.txt for labels.py's "0 @title_logo".

The art holds only the new words: every pixel of the Slime, Mario, the (R)
and the DS plate under the words is ',,' (the ROM's pixel stays), so nothing
of the original picture is in the file. The words take the kana's look: an
inside white at the top and running down through pink to magenta, a navy
outline about three pixels wide and a one-pixel white rim; they are drawn at
four times the size and each pixel takes the average colour of its 16, as
the nearest of the colours the kana use (the palette is not changed).

usage: titleart.py <extract dir> <font file> [line1 line2]
  The font is any heavy sans (the logo was drawn with Inter Black, SIL OFL);
  it is needed only to draw the art again, not to build.
"""
import os, struct, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import labels as L

SPR, PAL = 'Other_scene/title/v128_title_obj_00', 'Other_scene/title/title_obj_00.icl'
SS = 4                                          # drawn at 4x, then averaged
LINES = [(48, 12, 181, 45), (48, 50, 181, 83)]   # each line's inside: x0, y0, x1, y1 (the same width)
GRAD = [249, 41, 34, 39, 47, 42, 37, 46, 54, 44, 56, 60, 64, 65]   # the kana's, a row each
WHITE, NAVY, MAGENTA, RIM = 255, 128, 69, 254

def cell_px(ext):
    d = open(os.path.join(ext, 'files', SPR + '.knce'), 'rb').read()
    c = open(os.path.join(ext, 'files', SPR + '.knch'), 'rb').read()
    cell = L.read_cells(d, L.blocks(d)[1][0])[0]
    start, _ = L.knch_split(c)
    pcs = L.cell_pieces(cell, 128)
    x0 = min(p[0] for p in pcs); y0 = min(p[1] for p in pcs)
    W = max(p[0] + p[2] for p in pcs) - x0; H = max(p[1] + p[3] for p in pcs) - y0
    g = [[0] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            for pc in pcs:
                if pc[0] <= x + x0 < pc[0] + pc[2] and pc[1] <= y + y0 < pc[1] + pc[3]:
                    b, hi = L.pixel_addr(pc, x + x0 - pc[0], y + y0 - pc[1])
                    g[y][x] = c[start + b]; break
    return g, W, H

def main():
    ext, font = sys.argv[1], sys.argv[2]
    words = sys.argv[3:5] if len(sys.argv) > 4 else ['FORTUNE', 'STREET']
    g, W, H = cell_px(ext)
    p = open(os.path.join(ext, 'files', PAL), 'rb').read()
    rgb = [(lambda c: ((c & 31) * 8, (c >> 5 & 31) * 8, (c >> 10 & 31) * 8))(struct.unpack_from('<H', p, i * 2)[0])
           for i in range(256)]
    dark = lambda i: i and max(rgb[i][:2]) < 70 and rgb[i][2] < 45   # Mario's and the Slime's outline
    # what stays: the plate (and DS) at the bottom, the (R), the Slime to its
    # rightmost outline pixel left of x 49, Mario from his leftmost right of x 170
    keep = [[False] * W for _ in range(H)]
    for y in range(H):
        ks = [x for x in range(49) if dark(g[y][x])] if y >= 50 else []
        km = [x for x in range(170, W) if dark(g[y][x])] if y >= 38 else []
        for x in range(W):
            if not g[y][x]: continue
            keep[y][x] = (y >= 89 or 82 <= x <= 150 and y >= 86 or x >= 188 and 9 <= y <= 19
                          or y >= 50 and (x < 44 or ks and x <= ks[-1])
                          or y >= 38 and km and x >= km[0] or y >= 40 and x >= 190)
    allowed = sorted({g[y][x] for y in range(8, 84) for x in range(50, 170) if g[y][x]})
    near = lambda c: min(allowed, key=lambda i: sum((a - b) ** 2 for a, b in zip(rgb[i], c)))
    # the words' insides at 4x, each line stretched to its box
    fill = Image.new('L', (W * SS, H * SS), 0)
    for text, (x0, y0, x1, y1) in zip(words, LINES):
        f = ImageFont.truetype(font, 200); bb = f.getbbox(text)
        im = Image.new('L', (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4), 0)
        ImageDraw.Draw(im).text((2 - bb[0], 2 - bb[1]), text, font=f, fill=255)
        im = im.resize(((x1 - x0) * SS, (y1 - y0) * SS), Image.LANCZOS)
        fill.paste(im, (x0 * SS, y0 * SS), im)
    fm = fill.point(lambda v: 255 if v >= 128 else 0)
    def grow(m, r):
        for _ in range(int(r * SS)): m = m.filter(ImageFilter.MaxFilter(3))
        return m
    navy, rim = grow(fm, 2.75), grow(fm, 3.75)
    fp, npx, rp = fm.load(), navy.load(), rim.load()
    def inside(sy):
        for (_, y0, _, y1) in LINES:
            if y0 * SS <= sy < y1 * SS:
                f = (sy - y0 * SS) / ((y1 - y0) * SS)
                if f < 0.38: return rgb[WHITE]
                k = int((f - 0.38) / 0.03)
                return rgb[GRAD[k]] if k < len(GRAD) else rgb[MAGENTA]
        return rgb[MAGENTA]
    out = [[None] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if keep[y][x]: continue
            acc, n = [0, 0, 0], 0
            for sy in range(y * SS, y * SS + SS):
                for sx in range(x * SS, x * SS + SS):
                    c = inside(sy) if fp[sx, sy] else rgb[NAVY] if npx[sx, sy] else rgb[RIM] if rp[sx, sy] else None
                    if c: acc = [a + b for a, b in zip(acc, c)]; n += 1
            out[y][x] = near(tuple(v // n for v in acc)) if n * 2 >= SS * SS else 0
    # a white rim where the Slime's or Mario's outline now meets nothing
    for y in range(1, 89):
        for x in range(1, W - 1):
            if out[y][x] == 0 and any(keep[y + dy][x + dx] and dark(g[y + dy][x + dx])
                                      for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                out[y][x] = RIM
    path = os.path.join(os.path.dirname(HERE), 'graphics', 'art', 'title_logo.txt')
    with open(path, 'w') as fo:
        fo.write('# The title logo\'s words, drawn by english/tools/titleart.py <extract> Inter-Black.otf %s %s\n' % tuple(words))
        fo.write('# (,, : the ROM\'s pixel stays)\n')
        for r in out:
            fo.write(''.join(',,' if v is None else '..' if v == 0 else '%02x' % v for v in r) + '\n')
    print(path)

if __name__ == '__main__':
    main()
