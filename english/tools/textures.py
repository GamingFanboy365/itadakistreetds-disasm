#!/usr/bin/env python3
"""Redraw the words in 3D textures (english/graphics/textures.cfg).

usage: textures.py <rom files dir> <out files dir> [--preview DIR]

A texture is changed in its own pixels: palette indices only, so its palette
(and the model around it) stay as they are. Two kinds of file:

  * Nitro models (.nsbmd): the texture of that name in the file's TEX0 block
    (the dictionary there gives its offset, size and format);
  * masu/*.tximg (the board squares): bytes 0-2 format and size shifts as
    Tximg_LoadToVram reads them, the pixels from byte 8.

Only the paletted formats without compression (2: 4 colours, 3: 16, 4: 256)
are written.

textures.cfg, one command a line ('#' starts a comment):

  texture <path>[:<name>] ...   the textures the lines after it change, the
                                same pixels written into each (<name>: the
                                texture in a .nsbmd; the file's only one if
                                left out); paths as under the ROM's files/
  rows [x,y,w,h]                each row of the box cleared to the colour of
                                its pixel at x-1 (the banners' stripes)
  fill [x,y,w,h] N              the box filled with colour N
  ink font=12|10 letter=N shadow=N [outline=N]
                                colours of the text lines after it
  text [x,y,w,h] <text>         a line of the message font (12) or the
                                sprite font (10), centred in the box, its top
                                at y; a line wider than the box stops the build
  art [x,y] <name>              english/graphics/art/<name>.txt with its top
                                left corner at x,y: a hex digit a pixel, '.' 0,
                                ',' keeps the pixel there

The result goes to <out>/<path> (a file earlier steps already wrote there is
changed in place). --preview writes each changed texture as a PNG in its own
colours (for a .tximg, those of the .txplt of the same name).
"""
import argparse, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.dirname(HERE)
ROOT = os.path.dirname(ENG)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import labels  # noqa: E402

BPP = {2: 2, 3: 4, 4: 8}

def nitro_blocks(d):
    return {bytes(d[b:b + 4]): b for b in (struct.unpack_from('<I', d, 0x10 + 4 * i)[0]
                                    for i in range(struct.unpack_from('<H', d, 0xE)[0]))}

def nitro_dict(d, o):
    """[(name, entry bytes)] of a Nitro resource dictionary at o"""
    num = d[o + 1]
    p = o + struct.unpack_from('<H', d, o + 6)[0]
    es = struct.unpack_from('<H', d, p)[0]
    ents = [d[p + 4 + i * es: p + 4 + (i + 1) * es] for i in range(num)]
    names = p + 4 + num * es
    return [(bytes(d[names + 16 * i: names + 16 * i + 16]).split(b'\0')[0].decode('latin1'), e)
            for i, e in enumerate(ents)]

def locate(d, path, name):
    """(offset of the pixels, format, width, height) of a texture"""
    if path.endswith('.tximg'):
        return 8, d[0], 8 << d[1], 8 << d[2]
    t = nitro_blocks(d)[b'TEX0']
    tex_base = t + struct.unpack_from('<I', d, t + 0x14)[0]
    texs = {}
    for n, e in nitro_dict(d, t + struct.unpack_from('<H', d, t + 0x0E)[0]):
        prm = struct.unpack_from('<I', e, 0)[0]
        texs[n] = (tex_base + ((prm & 0xFFFF) << 3), (prm >> 26) & 7, 8 << ((prm >> 20) & 7), 8 << ((prm >> 23) & 7))
    if name is None:
        if len(texs) != 1: sys.exit('%s has %d textures: name one' % (path, len(texs)))
        name = next(iter(texs))
    if name not in texs: sys.exit('%s has no texture %s' % (path, name))
    return texs[name]

class Tex:
    def __init__(self, d, path, name):
        self.d, self.path = d, path
        self.off, self.fmt, self.w, self.h = locate(d, path, name)
        if self.fmt not in BPP: sys.exit('%s: format %d is not one this tool writes' % (path, self.fmt))
        self.bpp = BPP[self.fmt]
    def _at(self, x, y):
        if not (0 <= x < self.w and 0 <= y < self.h):
            sys.exit('%s: pixel %d,%d outside the %dx%d texture' % (self.path, x, y, self.w, self.h))
        i = (y * self.w + x) * self.bpp
        return self.off + i // 8, i % 8, (1 << self.bpp) - 1
    def get(self, x, y):
        b, s, m = self._at(x, y)
        return (self.d[b] >> s) & m
    def put(self, x, y, v):
        b, s, m = self._at(x, y)
        if v > m: sys.exit('%s: colour %d at %d,%d is more than this format has' % (self.path, v, x, y))
        self.d[b] = (self.d[b] & ~(m << s)) | (v << s)

def box(s):
    m = re.match(r'\[(\d+),(\d+)(?:,(\d+),(\d+))?\]$', s)
    if not m: sys.exit('textures.cfg: %r is not [x,y] or [x,y,w,h]' % s)
    return [int(v) for v in m.groups() if v is not None]

def apply(texs, cmd, ink, n):
    op = cmd.split(None, 2)
    for t in texs:
        if op[0] == 'rows':
            x, y, w, h = box(op[1])
            for yy in range(y, y + h):
                c = t.get(x - 1, yy)
                for xx in range(x, x + w): t.put(xx, yy, c)
        elif op[0] == 'fill':
            x, y, w, h = box(op[1])
            for yy in range(y, y + h):
                for xx in range(x, x + w): t.put(xx, yy, int(op[2], 0))
        elif op[0] == 'text':
            x, y, w, h = box(op[1])
            px, tw = labels.msg_text(op[2], ink['font'], outline=ink.get('outline') is not None)
            th = max(b for _, b in px) + 1
            if tw > w or th > h:
                sys.exit('textures.cfg:%d: %r is %dx%d, the box %dx%d' % (n, op[2], tw, th, w, h))
            x0 = x + (w - tw) // 2
            for (a, b), k in px.items():
                t.put(x0 + a, y + b, ink[k])
        elif op[0] == 'art':
            x, y = box(op[1])
            rows = labels.load_art(op[2])
            for yy, r in enumerate(rows):
                for xx, c in enumerate(r):
                    if c == ',': continue
                    t.put(x + xx, y + yy, 0 if c == '.' else int(c, 16))
        else:
            sys.exit('textures.cfg:%d: unknown command %r' % (n, op[0]))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rom_files'); ap.add_argument('files_out')
    ap.add_argument('--cfg', default=os.path.join(ENG, 'graphics', 'textures.cfg'))
    ap.add_argument('--preview')
    a = ap.parse_args()
    data, cur, ink, done = {}, [], {'font': 12}, []
    for n, line in enumerate(open(a.cfg, encoding='utf-8'), 1):
        line = line.split(' #')[0].rstrip() if not line.startswith('#') else ''
        if not line.strip(): continue
        if line.startswith('texture '):
            cur = []
            for spec in line.split()[1:]:
                path, _, name = spec.partition(':')
                if path not in data:
                    src = os.path.join(a.files_out, path)
                    if not os.path.exists(src): src = os.path.join(a.rom_files, path)
                    data[path] = bytearray(open(src, 'rb').read())
                cur.append(Tex(data[path], path, name or None))
                done.append((path, name or None))
        elif line.startswith('ink '):
            ink = {'font': 12}
            for kv in line.split()[1:]:
                k, _, v = kv.partition('=')
                ink[{'letter': 'letter', 'shadow': 'shadow', 'outline': 'outline', 'font': 'font'}[k]] = int(v, 0)
        else:
            if not cur: sys.exit('textures.cfg:%d: no texture line before it' % n)
            apply(cur, line.strip(), ink, n)
    for path, d in data.items():
        dst = os.path.join(a.files_out, path)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(d)
    print('%d texture(s) in %d file(s) redrawn' % (len(done), len(data)))
    if a.preview:
        preview(a, data, done)

def preview(a, data, done):
    import assets
    os.makedirs(a.preview, exist_ok=True)
    for path, name in done:
        d = bytes(data[path])
        if path.endswith('.tximg'):
            pd = open(os.path.join(a.rom_files, path[:-6] + '.txplt'), 'rb').read()
            cols = [assets.bgr555(c) for c in struct.unpack_from('<%dH' % (struct.unpack_from('<I', pd, 0)[0] // 2), pd, 4)]
            im = assets.draw_texture(d, d[0], 8 << d[1], 8 << d[2], 8, 0, lambda i: cols[i] if i < len(cols) else None)
            ims = [(os.path.basename(path), im)]
        else:
            bl = assets.nitro_blocks(d)
            pairs = assets.mdl_pairs(d, bl[b'MDL0']) if b'MDL0' in bl else {}
            ims = [(os.path.basename(path) + '.' + n, im) for n, im, _, _ in assets.tex0_textures(d, pairs)
                   if name is None or n == name]
        for fn, im in ims:
            im.save(os.path.join(a.preview, fn + '.png'))

if __name__ == '__main__':
    main()
