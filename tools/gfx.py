#!/usr/bin/env python3
"""Minimal NDS tile graphics helpers (raw .icg character data / .icl palettes).

usage: gfx.py png <tiles.icg> <palette.icl> <out.png> [--bpp 4|8] [--width tiles] [--pal-index n]
"""
import argparse, struct
from PIL import Image

def read_palette(data):
    pal = []
    for i in range(0, len(data) - 1, 2):
        c = struct.unpack_from('<H', data, i)[0]
        r, g, b = c & 31, (c >> 5) & 31, (c >> 10) & 31
        pal.append((r << 3 | r >> 2, g << 3 | g >> 2, b << 3 | b >> 2))
    return pal

def tiles_to_image(data, pal, bpp=4, width=16, pal_off=0):
    tsz = 8 * bpp
    n = len(data) // tsz
    h = (n + width - 1) // width
    img = Image.new('RGB', (width * 8, h * 8), (255, 0, 255))
    px = img.load()
    for t in range(n):
        tx, ty = (t % width) * 8, (t // width) * 8
        tile = data[t * tsz:(t + 1) * tsz]
        for y in range(8):
            for x in range(8):
                if bpp == 4:
                    b = tile[y * 4 + x // 2]; v = (b >> 4) if x & 1 else (b & 15)
                else:
                    v = tile[y * 8 + x]
                v += pal_off
                px[tx + x, ty + y] = pal[v] if v < len(pal) else (v * 16 & 255,) * 3
    return img

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd'); ap.add_argument('tiles'); ap.add_argument('pal'); ap.add_argument('out')
    ap.add_argument('--bpp', type=int, default=4); ap.add_argument('--width', type=int, default=16)
    ap.add_argument('--pal-index', type=int, default=0); ap.add_argument('--scale', type=int, default=2)
    a = ap.parse_args()
    pal = read_palette(open(a.pal, 'rb').read())
    img = tiles_to_image(open(a.tiles, 'rb').read(), pal, a.bpp, a.width, a.pal_index * (16 if a.bpp == 4 else 0))
    img.resize((img.width * a.scale, img.height * a.scale), Image.NEAREST).save(a.out)
