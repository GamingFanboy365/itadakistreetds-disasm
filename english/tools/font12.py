#!/usr/bin/env python3
"""Write english/font/latin12.txt into a copy of arm9.bin (English patch only).

usage: font12.py <arm9.bin> <out arm9.bin> [--glyphs english/font/latin12.txt]
                 [--preview out.png [--text "sample"]]

Each glyph replaces the 30-byte slot of its code in gFontGlyphs12 (0x020C8A10)
and its byte in gFontGlyphWidths (0x020B75B0); docs/formats/font.md has the
format: 12 rows, 2 bpp MSB-first, packed at <width> pixels per row, value 3 =
background, 1 = letter, 2 = shadow.  --preview draws the patched font's glyphs
for --text (ASCII through english/font/charmap_en.txt and config/charmap.txt)
the way a message window lays them out (one gap column before each glyph)
and prints each line's width in pixels, 4x enlarged.
"""
import argparse, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.dirname(HERE)
ROOT = os.path.dirname(ENG)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import msgtool  # noqa: E402

ARM9 = 0x02000000
GLYPHS, WIDTHS, NGLYPH = 0x020C8A10 - ARM9, 0x020B75B0 - ARM9, 743

def parse(path):
    glyphs, cur = {}, None
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        if line.startswith('=='):
            f = line[2:].split()
            code = int(f[0], 16)
            width = next((int(x[6:]) for x in f[1:] if x.startswith('width=')), None)
            cur = glyphs[code] = {'rows': [], 'width': width, 'line': n}
        elif cur is None or not line.strip():
            continue  # the comment block before the first glyph, or a blank line
        else:
            if set(line) - set('.#o'): sys.exit('%s:%d: only . # o allowed' % (path, n))
            cur['rows'].append(line)
    for code, g in glyphs.items():
        if len(g['rows']) > 10: sys.exit('%s:%d: more than 10 rows' % (path, g['line']))
        cols = max([len(r) for r in g['rows']] or [0])
        w = g['width'] if g['width'] is not None else cols + 1
        if not 1 <= w <= 10 or cols > w: sys.exit('%s:%d: width %d does not fit' % (path, g['line'], w))
        px = [[3] * w for _ in range(12)]
        hand = any('o' in r for r in g['rows'])
        for y, r in enumerate(g['rows']):
            for x, ch in enumerate(r):
                if ch == '#': px[y + 1][x] = 1
                elif ch == 'o': px[y + 1][x] = 2
        if not hand:
            for y in range(12):
                for x in range(w):
                    if px[y][x] == 3 and ((x and px[y][x - 1] == 1) or (y and px[y - 1][x] == 1)):
                        px[y][x] = 2
        g['px'], g['w'] = px, w
    return glyphs

def pack(px, w):
    bits = ''.join(format(v, '02b') for row in px for v in row)
    bits += '0' * (-len(bits) % 8)
    data = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))
    return data + bytes(30 - len(data))

def unpack(slot, w):
    bits = ''.join(format(b, '08b') for b in slot)
    return [[int(bits[2 * (y * w + x):2 * (y * w + x) + 2], 2) for x in range(w)] for y in range(12)]

def patch(arm9, glyphs):
    d = bytearray(arm9)
    for code, g in glyphs.items():
        i = code - 0x80
        if not 0 <= i < NGLYPH: sys.exit('code %x is not a font glyph' % code)
        d[GLYPHS + 30 * i: GLYPHS + 30 * i + 30] = pack(g['px'], g['w'])
        d[WIDTHS + i] = g['w']
    return bytes(d)

def preview(d, text, out):
    from PIL import Image
    cm = msgtool.load_charmap()
    inv = dict(msgtool._canon(cm)); inv.update({ch: c for c, ch in msgtool.load_alias(os.path.join(ENG, 'font', 'charmap_en.txt')).items()})
    lines = text.split('\n')
    rows = []
    for ln in lines:
        x, cols = 0, []
        for ch in ln:
            i = inv[ch] - 0x80; w = d[WIDTHS + i]
            x += 1  # the message window's gap column
            cols.append((x, unpack(d[GLYPHS + 30 * i: GLYPHS + 30 * i + 30], w), w)); x += w
        rows.append((x, cols))
        print('%4d px  %s' % (x, ln))
    W = max(x for x, _ in rows) + 4; H = 16 * len(rows) + 4
    pal = {0: (255, 0, 255), 1: (40, 40, 40), 2: (170, 160, 140), 3: (250, 240, 210)}
    im = Image.new('RGB', (W, H), pal[3]); p = im.load()
    for li, (_, cols) in enumerate(rows):
        for x0, px, w in cols:
            for y in range(12):
                for x in range(w):
                    p[2 + x0 + x, 2 + li * 16 + 2 + y] = pal[px[y][x]]
    im.resize((W * 4, H * 4), Image.NEAREST).save(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('arm9'); ap.add_argument('out')
    ap.add_argument('--glyphs', default=os.path.join(ENG, 'font', 'latin12.txt'))
    ap.add_argument('--preview'); ap.add_argument('--text', default='The quick brown fox jumps over the lazy dog.\nPACK MY BOX WITH FIVE DOZEN LIQUOR JUGS!\n0123456789 "Yes?" 50% & 1/2, a-b: c; <d> \'e\'')
    a = ap.parse_args()
    glyphs = parse(a.glyphs)
    d = patch(open(a.arm9, 'rb').read(), glyphs)
    open(a.out, 'wb').write(d)
    print('%d Latin glyphs written to %s' % (len(glyphs), a.out))
    if a.preview: preview(d, a.text, a.preview)

if __name__ == '__main__':
    main()
