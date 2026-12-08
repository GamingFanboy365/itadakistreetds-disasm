#!/usr/bin/env python3
"""Export / import background graphics (.icg tiles, .icl palette, .isc map)
as indexed PNGs, for editing graphics such as ones with Japanese text.

usage:
  gfxedit.py export-sheet <tiles.icg|.knch> <pal.icl> <out.png> [--bpp 4|8] [--width 16] [--pal-row n]
  gfxedit.py import-sheet <in.png> <out.icg|.knch>
  gfxedit.py export-map <tiles.icg> <pal.icl> <map.isc> <out.png> --width W [--bpp 4|8] [--tile-offset n]
  gfxedit.py import-map <in.png> <out.icg> <out.isc> [--max-tiles n]
  gfxedit.py import-palette <in.png> <out.icl>      (palette of an exported PNG -> BGR555)
  gfxedit.py selftest <tiles.icg> <pal.icl> <map.isc> --width W [--bpp 4|8] [--tile-offset n]

PNGs are palette images whose pixel values are the hardware colour indices:
for 4bpp, row * 16 + colour, the row coming from the map entry (bits 12-15)
or --pal-row for a sheet; for 8bpp, the colour itself.  Edit them with a
tool that keeps the palette indices (no colour reduction or re-sorting).

export writes <out.png>.json next to the PNG with the source files and
settings; import reads it, so import needs only the edited PNG.  When a source
file is under an extracted ROM's files/ directory, its path inside the ROM is
kept too ("rom"), so `make english` can find it from a PNG committed under
english/graphics/ on any machine.

A sheet can also be a sprite tile file (.knch, "KnCH" header): its header is
kept and only the tiles are exported and imported; the tile count stays the
same.  Sprites whose tiles are inside the .knce (no .knch) are not supported.

import-map rebuilds tiles from the image cell by cell, in the orientation the
map entry's flips give.  Cells that changed point at an existing tile with the
same pixels, or at a new tile appended to the tile set; tiles already in the
set are left alone, because other maps often share the set.  --in-place
instead rewrites a tile whose cells all agree (only safe when no other map
uses it).  --max-tiles caps the total (default 1024, the 10-bit tile field).
An unchanged image gives back the original files byte for byte.

Which .icg/.icl/.isc go together, the map width, depth and tile offset come
from the code; `make assets` lists them in build/assets/manifest.txt.
"""
import argparse, json, os, struct, sys
from PIL import Image

def read_palette(data):
    pal = []
    for i in range(0, len(data) - 1, 2):
        c = struct.unpack_from('<H', data, i)[0]
        r, g, b = c & 31, (c >> 5) & 31, (c >> 10) & 31
        pal.append((r << 3 | r >> 2, g << 3 | g >> 2, b << 3 | b >> 2))
    return pal

def png_palette(icl):
    pal = read_palette(icl)
    pal += [(255, 0, 255)] * (256 - len(pal))     # colours the file does not have
    return [c for rgb in pal[:256] for c in rgb]

def decode_tile(data, bpp):
    if bpp == 4:
        return [(b >> s) & 15 for b in data for s in (0, 4)]
    return list(data)

def encode_tile(px, bpp):
    if bpp == 4:
        return bytes(px[i] | px[i + 1] << 4 for i in range(0, 64, 2))
    return bytes(px)

def flip(px, h, v):
    rows = [px[y * 8:y * 8 + 8] for y in range(8)]
    if h: rows = [r[::-1] for r in rows]
    if v: rows = rows[::-1]
    return [p for r in rows for p in r]

def split_tiles(icg, bpp):
    tsz = 8 * bpp
    return [decode_tile(icg[i:i + tsz], bpp) for i in range(0, len(icg) - tsz + 1, tsz)]

def rom_path(path):
    """Path inside the ROM's file system when path is under an extracted files/ dir."""
    parts = os.path.abspath(path).split(os.sep)
    if 'files' not in parts: return None
    i = len(parts) - 1 - parts[::-1].index('files')
    return '/'.join(parts[i + 1:])

def save(img, path, meta):
    rom = {k: rom_path(meta[k]) for k in ('icg', 'icl', 'isc') if k in meta}
    if all(rom.values()): meta['rom'] = rom
    img.save(path)
    json.dump(meta, open(path + '.json', 'w'), indent=1)

def load_meta(path):
    mp = path + '.json'
    if not os.path.exists(mp): sys.exit('%s: missing (export writes it)' % mp)
    return json.load(open(mp))

def indexed_image(path, w, h):
    img = Image.open(path)
    if img.mode != 'P': sys.exit('%s: not a palette image (mode %s); keep it indexed' % (path, img.mode))
    if img.size != (w, h): sys.exit('%s: size %dx%d, expected %dx%d' % (path, img.size[0], img.size[1], w, h))
    return img.load()

def cell(px, cx, cy):
    return [px[cx * 8 + x, cy * 8 + y] for y in range(8) for x in range(8)]

# ---------------------------------------------------------------- sheets

def knch_split(data):
    """(header, tile bytes) of a .knch, or (b'', data) for anything else."""
    if data[:4] != b'KnCH': return b'', data
    start = 4 + struct.unpack_from('<H', data, 8)[0]
    n = struct.unpack_from('<H', data, 10)[0]
    if data[start + n:]: sys.exit('.knch: %d bytes after the tile data' % len(data[start + n:]))
    return data[:start], data[start:start + n]

def export_sheet(a):
    head, icg = knch_split(open(a.icg, 'rb').read())
    icl = open(a.icl, 'rb').read()
    tiles = split_tiles(icg, a.bpp)
    w = a.width; h = (len(tiles) + w - 1) // w
    img = Image.new('P', (w * 8, h * 8), 0); img.putpalette(png_palette(icl))
    px = img.load()
    base = a.pal_row * 16 if a.bpp == 4 else 0
    for t, tile in enumerate(tiles):
        for i, v in enumerate(tile):
            px[(t % w) * 8 + i % 8, (t // w) * 8 + i // 8] = base + v
    save(img, a.out, {'kind': 'sheet', 'icg': a.icg, 'icl': a.icl, 'bpp': a.bpp,
                      'width': w, 'tiles': len(tiles), 'pal_row': a.pal_row,
                      'tail': icg[len(tiles) * 8 * a.bpp:].hex(), 'knch_header': head.hex()})

def import_sheet(a, png=None, out_icg=None):
    png = png or a.png; out_icg = out_icg or a.out_icg
    a = argparse.Namespace(png=png, out_icg=out_icg)
    m = load_meta(a.png)
    if m.get('kind') != 'sheet': sys.exit('%s: not exported with export-sheet' % png)
    w, n, bpp = m['width'], m['tiles'], m['bpp']
    px = indexed_image(a.png, w * 8, ((n + w - 1) // w) * 8)
    out = bytearray()
    for t in range(n):
        c = cell(px, t % w, t // w)
        if bpp == 4:
            rows = {v >> 4 for v in c}
            if len(rows) > 1: sys.exit('tile %d mixes palette rows %s' % (t, sorted(rows)))
            c = [v & 15 for v in c]
        out += encode_tile(c, bpp)
    out += bytes.fromhex(m.get('tail', ''))
    head = bytes.fromhex(m.get('knch_header', ''))
    open(a.out_icg, 'wb').write(head + out)

# ---------------------------------------------------------------- maps

def export_map(a):
    icg, icl, isc = (open(p, 'rb').read() for p in (a.icg, a.icl, a.isc))
    tiles = split_tiles(icg, a.bpp)
    ents = struct.unpack('<%dH' % (len(isc) // 2), isc[:len(isc) // 2 * 2])
    w = a.width; h = (len(ents) + w - 1) // w
    img = Image.new('P', (w * 8, h * 8), 0); img.putpalette(png_palette(icl))
    px = img.load()
    for i, e in enumerate(ents):
        t = (e & 0x3FF) - a.tile_offset
        tile = tiles[t] if 0 <= t < len(tiles) else [0] * 64
        tile = flip(tile, e & 0x400, e & 0x800)
        base = (e >> 12) * 16 if a.bpp == 4 else 0
        for j, v in enumerate(tile):
            px[(i % w) * 8 + j % 8, (i // w) * 8 + j // 8] = base + v
    save(img, a.out, {'kind': 'map', 'icg': a.icg, 'icl': a.icl, 'isc': a.isc, 'bpp': a.bpp,
                      'width': w, 'tile_offset': a.tile_offset})

def import_map(a, png=None, out_icg=None, out_isc=None, max_tiles=1024, in_place=False, quiet=False,
               src_icg=None, src_isc=None):
    """src_icg / src_isc: start from these files instead of the exported ones
    (make english chains several edits of one tile set this way)."""
    png = png or a.png
    m = load_meta(png)
    if m.get('kind') != 'map': sys.exit('%s: not exported with export-map' % png)
    bpp, w, off = m['bpp'], m['width'], m['tile_offset']
    icg, isc = open(src_icg or m['icg'], 'rb').read(), open(src_isc or m['isc'], 'rb').read()
    tsz = 8 * bpp
    tiles = split_tiles(icg, bpp)
    tail = icg[len(tiles) * tsz:]
    ents = list(struct.unpack('<%dH' % (len(isc) // 2), isc[:len(isc) // 2 * 2]))
    px = indexed_image(png, w * 8, ((len(ents) + w - 1) // w) * 8)

    # what each cell wants, in the tile's own (unflipped) orientation
    want = {}
    for i, e in enumerate(ents):
        c = cell(px, i % w, i // w)
        row = e >> 12
        if bpp == 4:
            rows = {v >> 4 for v in c}
            if rows != {row}:
                if len(rows) > 1: sys.exit('cell %d,%d mixes palette rows %s' % (i % w, i // w, sorted(rows)))
                row = rows.pop()          # whole cell moved to another row
            c = [v & 15 for v in c]
        want[i] = (flip(c, e & 0x400, e & 0x800), row)

    new_tiles = list(tiles)
    index = {}
    for n, tl in enumerate(tiles): index.setdefault(tuple(tl), n)
    users = {}
    for i, e in enumerate(ents):
        users.setdefault((e & 0x3FF) - off, []).append(i)
    added = changed = reused = 0
    for t, cells in sorted(users.items()):
        inside = 0 <= t < len(tiles)
        orig = tuple(tiles[t]) if inside else tuple([0] * 64)
        groups = {}
        for i in cells: groups.setdefault(tuple(want[i][0]), []).append(i)
        if list(groups) == [orig]: continue                       # unchanged
        if in_place and inside and len(groups) == 1:
            new_tiles[t] = list(next(iter(groups))); changed += 1; continue
        for data, cl in groups.items():
            if data == orig: continue
            if data in index: nt = index[data]; reused += 1
            else:
                new_tiles.append(list(data)); nt = len(new_tiles) - 1
                index[data] = nt; added += 1
            if nt + off >= max_tiles: sys.exit('more than %d tiles needed' % max_tiles)
            for i in cl: ents[i] = (ents[i] & 0xFC00) | (nt + off)
    for i, e in enumerate(ents):
        if bpp == 4: ents[i] = (e & 0x0FFF) | (want[i][1] << 12)
    out_icg = out_icg or a.out_icg; out_isc = out_isc or a.out_isc
    open(out_icg, 'wb').write(b''.join(encode_tile(t, bpp) for t in new_tiles) + tail)
    open(out_isc, 'wb').write(struct.pack('<%dH' % len(ents), *ents) + isc[len(ents) * 2:])
    if not quiet:
        print('%d tile(s) rewritten in place, %d added, %d cell group(s) pointed at existing tiles' % (changed, added, reused))
        if added: print('the tile set grew to %d tiles: check that it still fits its VRAM char block' % len(new_tiles))

def import_palette(a):
    m = load_meta(a.png)
    n = len(open(m['icl'], 'rb').read()) // 2
    pal = Image.open(a.png).getpalette()
    out = bytearray()
    for i in range(n):
        r, g, b = pal[i * 3:i * 3 + 3]
        out += struct.pack('<H', (r >> 3) | (g >> 3) << 5 | (b >> 3) << 10)
    open(a.out_icl, 'wb').write(out)

def selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    a.out = os.path.join(d, 'x.png'); export_map(a)
    import_map(a, a.out, os.path.join(d, 'x.icg'), os.path.join(d, 'x.isc'), quiet=True)
    ok = (open(os.path.join(d, 'x.icg'), 'rb').read() == open(a.icg, 'rb').read() and
          open(os.path.join(d, 'x.isc'), 'rb').read() == open(a.isc, 'rb').read())
    print('%s: %s' % (a.isc, 'round-trip OK' if ok else 'round-trip DIFFERS'))
    return ok

def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('export-sheet'); p.add_argument('icg'); p.add_argument('icl'); p.add_argument('out')
    p.add_argument('--bpp', type=int, default=4); p.add_argument('--width', type=int, default=16)
    p.add_argument('--pal-row', type=int, default=0)
    p = sp.add_parser('import-sheet'); p.add_argument('png'); p.add_argument('out_icg')
    for name in ('export-map', 'selftest'):
        p = sp.add_parser(name); p.add_argument('icg'); p.add_argument('icl'); p.add_argument('isc')
        if name == 'export-map': p.add_argument('out')
        p.add_argument('--width', type=int, required=True); p.add_argument('--bpp', type=int, default=4)
        p.add_argument('--tile-offset', type=int, default=0)
    p = sp.add_parser('import-palette'); p.add_argument('png'); p.add_argument('out_icl')
    p = sp.add_parser('import-map'); p.add_argument('png'); p.add_argument('out_icg'); p.add_argument('out_isc')
    p.add_argument('--max-tiles', type=int, default=1024)
    p.add_argument('--in-place', action='store_true', help='rewrite a tile in place when all its cells agree (only if no other map uses it)')
    a = ap.parse_args()
    if a.cmd == 'export-sheet': export_sheet(a)
    elif a.cmd == 'import-sheet': import_sheet(a)
    elif a.cmd == 'export-map': export_map(a)
    elif a.cmd == 'import-palette': import_palette(a)
    elif a.cmd == 'import-map': import_map(a, max_tiles=a.max_tiles, in_place=a.in_place)
    else: sys.exit(0 if selftest(a) else 1)

if __name__ == '__main__':
    main()
