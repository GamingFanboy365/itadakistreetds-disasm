#!/usr/bin/env python3
"""Give the 10x10 sprite font Latin glyphs with their own widths (English patch).

usage: font10.py <arm9.bin> <out arm9.bin> [--glyphs english/font/latin10.txt]
                 [--resident out.bin] [--preview out.png [--text "sample"]]

1. Draws english/font/latin10.txt into gFontGlyphs10x10 (0x020C4180, 25 bytes
   a glyph: 10x10 pixels, 2 bpp, row-major, MSB-first; colour 0 = blank).
2. Assembles english/hacks/vwf10.s and writes it over the blank glyph slots
   of codes 0x189-0x18E, with each new glyph's advance in its table.
3. Turns "mov r8, r0" at 0x02044B24 in TextCanvas_PutGlyph into a branch to
   it, so the pen moves by the glyph's advance instead of 10 px.
4. With --resident <out.bin>: links english/hacks/vwf10_measure.s at
   0x02256FE0 into that file (english/tools/strings.py puts it at the start
   of the block the ARM9 binary loads there at boot) and makes
   TextSprite_SetString centre and right-align with the same widths.

The input may already carry the 12-pixel font changes (font12.py); only the
bytes above are touched, and each is checked before it is overwritten.
--preview draws --text the way TextCanvas_PutGlyph lays it out, 4x enlarged.
"""
import argparse, os, struct, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.dirname(HERE)
ROOT = os.path.dirname(ENG)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import msgtool  # noqa: E402

ARM9 = 0x02000000
GLYPHS = 0x020C4180 - ARM9
FREE_START, FREE_END = GLYPHS + 25 * (0x189 - 0x80), GLYPHS + 25 * (0x18F - 0x80)
HOOK = (FREE_START + 3) & ~3              # 0x020C5B5C - ARM9
PATCH_AT, PATCH_WAS = 0x02044B24 - ARM9, 0xE1A08000     # mov r8, r0
FIRST, COUNT = 0x120, 105                 # codes with an entry in Vwf10_Widths
RESIDENT = 0x02256FE0                     # the block strings.py adds (english/tools/strings.py)
FONT_UTF16_TO_GLYPH = 0x02042FC8
# TextSprite_SetString: bl wcslen; tst r4, #0x40; mov r1, #0
MEASURE_AT = 0x02053648 - ARM9
MEASURE_WAS = (0xEBFF556C, 0xE3140040, 0xE3A01000)
MEASURE_TO = 0x02053678

def parse(path):
    glyphs, cur = {}, None
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        if line.startswith('=='):
            f = line[2:].split()
            width = next((int(x[6:]) for x in f[1:] if x.startswith('width=')), None)
            cur = glyphs[int(f[0], 16)] = {'rows': [], 'width': width, 'line': n}
        elif cur is None or not line.strip():
            continue
        else:
            if set(line) - set('.#'): sys.exit('%s:%d: only . and # allowed' % (path, n))
            cur['rows'].append(line)
    for code, g in glyphs.items():
        if not FIRST <= code < FIRST + COUNT: sys.exit('%s:%d: code %X has no width entry' % (path, g['line'], code))
        if len(g['rows']) > 8: sys.exit('%s:%d: more than 8 rows' % (path, g['line']))
        cols = max([len(r) for r in g['rows']] or [0])
        if cols > 7: sys.exit('%s:%d: more than 7 columns' % (path, g['line']))
        px = [[0] * 10 for _ in range(10)]
        for y, r in enumerate(g['rows']):
            for x, ch in enumerate(r):
                if ch == '#': px[y + 1][x + 1] = 1
        for y in range(10):                       # shadow: right and down
            for x in range(10):
                if px[y][x] == 0 and ((x and px[y][x - 1] == 1) or (y and px[y - 1][x] == 1)):
                    px[y][x] = 2
        ink = [[px[y][x] for x in range(10)] for y in range(10)]
        for y in range(10):                       # outline around both
            for x in range(10):
                if ink[y][x] == 0 and any(ink[j][i] for j in range(max(0, y - 1), min(10, y + 2))
                                          for i in range(max(0, x - 1), min(10, x + 2))):
                    px[y][x] = 3
        g['px'] = px
        g['adv'] = g['width'] if g['width'] is not None else cols + 2
    return glyphs

def pack(px):
    bits = ''.join(format(v, '02b') for row in px for v in row)
    return bytes(int(bits[i:i + 8], 2) for i in range(0, 200, 8))

def unpack(slot):
    bits = ''.join(format(b, '08b') for b in slot)
    return [[int(bits[2 * (y * 10 + x):2 * (y * 10 + x) + 2], 2) for x in range(10)] for y in range(10)]

def assemble():
    src = os.path.join(ENG, 'hacks', 'vwf10.s')
    with tempfile.TemporaryDirectory() as t:
        obj, raw = os.path.join(t, 'v.o'), os.path.join(t, 'v.bin')
        subprocess.check_call(['arm-none-eabi-as', '-mcpu=arm946e-s', src, '-o', obj])
        subprocess.check_call(['arm-none-eabi-objcopy', '-O', 'binary', obj, raw])
        syms = subprocess.check_output(['arm-none-eabi-nm', obj]).decode().split('\n')
        code = open(raw, 'rb').read()
    table = next(int(s.split()[0], 16) for s in syms if s.endswith(' Vwf10_Widths'))
    return code[:table + COUNT], table

def bl(at, to):
    return 0xEB000000 | (((to - at - 8) >> 2) & 0xFFFFFF)

def measure(d, table_addr, out):
    """link vwf10_measure.s at RESIDENT into out, branch TextSprite_SetString to it"""
    if struct.unpack_from('<3I', d, MEASURE_AT) != MEASURE_WAS:
        sys.exit('0x02053648 is not "bl wcslen; tst r4, #0x40; mov r1, #0"')
    src = os.path.join(ENG, 'hacks', 'vwf10_measure.s')
    with tempfile.TemporaryDirectory() as t:
        obj, elf = os.path.join(t, 'm.o'), os.path.join(t, 'm.elf')
        subprocess.check_call(['arm-none-eabi-as', '-mcpu=arm946e-s', src, '-o', obj])
        subprocess.check_call(['arm-none-eabi-ld', '-Ttext=0x%X' % RESIDENT, '-e', 'Vwf10_Measure',
                               '--defsym', 'Font_Utf16ToGlyph=0x%X' % FONT_UTF16_TO_GLYPH,
                               '--defsym', 'Vwf10_Widths=0x%X' % table_addr, obj, '-o', elf])
        subprocess.check_call(['arm-none-eabi-objcopy', '-O', 'binary', '-j', '.text', elf, out])
        syms = subprocess.check_output(['arm-none-eabi-nm', elf]).decode().split('\n')
    entry = next(int(s.split()[0], 16) for s in syms if s.endswith(' Vwf10_Measure'))
    a = MEASURE_AT + ARM9
    struct.pack_into('<3I', d, MEASURE_AT, bl(a, entry), 0xE1A01000,      # mov r1, r0
                     0xEA000000 | (((MEASURE_TO - (a + 8) - 8) >> 2) & 0xFFFFFF))

def patch(arm9, glyphs, resident=None):
    d = bytearray(arm9)
    if any(d[FREE_START:FREE_END]): sys.exit('glyph slots 0x189-0x18E are not blank')
    if struct.unpack_from('<I', d, PATCH_AT)[0] != PATCH_WAS: sys.exit('0x02044B24 is not "mov r8, r0"')
    code, table = assemble()
    if HOOK + len(code) > FREE_END: sys.exit('vwf10.s does not fit in %d bytes' % (FREE_END - HOOK))
    code = bytearray(code)
    for c, g in glyphs.items():
        i = c - 0x80
        d[GLYPHS + 25 * i: GLYPHS + 25 * i + 25] = pack(g['px'])
        code[table + c - FIRST] = g['adv']
    d[HOOK:HOOK + len(code)] = code
    off = ((HOOK - PATCH_AT - 8) >> 2) & 0xFFFFFF
    struct.pack_into('<I', d, PATCH_AT, 0xEB000000 | off)
    if resident: measure(d, ARM9 + HOOK + table, resident)
    return bytes(d)

def advance(d, code):
    if FIRST <= code < FIRST + COUNT and struct.unpack_from('<I', d, PATCH_AT)[0] != PATCH_WAS:
        _, table = assemble()
        w = d[HOOK + table + code - FIRST]
        if w: return w
    return 10

def preview(d, text, out):
    from PIL import Image
    cm = msgtool.load_charmap()
    inv = dict(msgtool._canon(cm)); inv.update({ch: c for c, ch in msgtool.load_alias(os.path.join(ENG, 'font', 'charmap_en.txt')).items()})
    lines = text.split('\n')
    pal = {1: (250, 250, 250), 2: (120, 130, 170), 3: (16, 32, 74)}
    W = 4 + max(sum(advance(d, inv[ch]) for ch in ln) + 10 for ln in lines); H = 12 * len(lines) + 4
    im = Image.new('RGB', (W, H), (16, 32, 74)); p = im.load()
    for li, ln in enumerate(lines):
        x = 2
        for ch in ln:
            c = inv[ch]; px = unpack(d[GLYPHS + 25 * (c - 0x80): GLYPHS + 25 * (c - 0x80) + 25])
            for y in range(10):
                for i in range(10):
                    if px[y][i] and p[x + i, 2 + 12 * li + y] == (16, 32, 74):   # BlitGlyph keeps painted pixels
                        p[x + i, 2 + 12 * li + y] = pal[px[y][i]]
            x += advance(d, c)
        print('%4d px  %s' % (x - 2, ln))
    im.resize((W * 4, H * 4), Image.NEAREST).save(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('arm9'); ap.add_argument('out')
    ap.add_argument('--glyphs', default=os.path.join(ENG, 'font', 'latin10.txt'))
    ap.add_argument('--resident', help='link vwf10_measure.s for the boot-loaded block into this file')
    ap.add_argument('--preview'); ap.add_argument('--text', default='The quick brown fox jumps over the lazy dog.\nPACK MY BOX WITH FIVE DOZEN LIQUOR JUGS!\n0123456789 "Yes?" 50% & 1/2, a-b: c; <d> \'e\'')
    a = ap.parse_args()
    glyphs = parse(a.glyphs)
    d = patch(open(a.arm9, 'rb').read(), glyphs, a.resident)
    open(a.out, 'wb').write(d)
    print('%d Latin glyphs and variable widths written to the 10x10 font in %s' % (len(glyphs), a.out))
    if a.preview: preview(d, a.text, a.preview)

if __name__ == '__main__':
    main()
