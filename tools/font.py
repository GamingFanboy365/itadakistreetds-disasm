#!/usr/bin/env python3
"""Itadaki Street DS 10x10 2bpp message font (ARM9 static data at 0x020C4180).

Glyph g (text code c = g + 0x80) is 25 bytes at FONT + g*25: 100 pixels, row
major, 10 per row, 2 bits each, most significant bits first.

usage: font.py png <arm9.bin> <out.png> [--count N]
"""
import argparse, struct
from PIL import Image, ImageDraw

ARM9_BASE = 0x02000000
FONT_ADDR = 0x020C4180
FONT_END = 0x020C8A10
GLYPH_W = GLYPH_H = 10
GLYPH_BYTES = 25
SHADES = [(255, 255, 255), (40, 40, 40), (120, 120, 120), (200, 200, 200)]

def glyphs(arm9):
    data = arm9[FONT_ADDR - ARM9_BASE:FONT_END - ARM9_BASE]
    out = []
    for g in range(len(data) // GLYPH_BYTES):
        b = data[g * GLYPH_BYTES:(g + 1) * GLYPH_BYTES]
        px = []
        for byte in b:
            for s in (6, 4, 2, 0): px.append((byte >> s) & 3)
        out.append([px[y * 10:(y + 1) * 10] for y in range(10)])
    return out

def sheet(gl, cols=32, scale=3, labels=True):
    cw, ch = GLYPH_W + 2, GLYPH_H + 2
    lab = 40 if labels else 0
    rows = (len(gl) + cols - 1) // cols
    img = Image.new('RGB', (lab + cols * cw * scale, rows * ch * scale), (255, 200, 255))
    d = ImageDraw.Draw(img)
    for i, g in enumerate(gl):
        ox, oy = lab + (i % cols) * cw * scale, (i // cols) * ch * scale
        for y in range(10):
            for x in range(10):
                d.rectangle([ox + x * scale, oy + y * scale, ox + (x + 1) * scale - 1, oy + (y + 1) * scale - 1], fill=SHADES[g[y][x]])
        if labels and i % cols == 0:
            d.text((2, oy + 8), '%03X' % (i + 0x80), fill=(0, 0, 0))
    return img

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd'); ap.add_argument('arm9'); ap.add_argument('out')
    ap.add_argument('--start', type=int, default=0); ap.add_argument('--count', type=int, default=10000)
    a = ap.parse_args()
    gl = glyphs(open(a.arm9, 'rb').read())
    print(len(gl), 'glyphs')
    sheet(gl[a.start:a.start + a.count]).save(a.out)
