#!/usr/bin/env python3
"""Check translated lines against the width of the window they are drawn in.

usage: textcheck.py [--extract build/extract] [english/text/<path>.txt ...]

Message windows do not wrap: TextBox_DrawText stops a line at the window's
edge and drops the rest of it.  For every message in english/text/ this
measures each line with the English font (english/font/latin12.txt) the way
a window draws it (one gap column before each glyph) and compares it with the
limit for that message in english/text/limits.cfg.

A limit written "fixed10 <px>" is for text drawn with the 10x10 sprite font
(TextCanvas_PutGlyph): its Latin glyphs advance by their widths from
english/font/latin10.txt (english/hacks/vwf10.s), every other glyph 10 px.
One written "bg <px>" is for 12-pixel glyphs drawn into a background row by
TextCanvas_DrawUtf16PropBg0 (TextCanvas_PutGlyphProp), which advances by the
glyph's width alone, with no gap column (the stock list, measured in an
emulator: "Port Prospe" covers x 10-68).

Inserted text (names, numbers) has no fixed width; each control code that
inserts some counts as the width in PLACEHOLDER below, a generous guess,
except the board data's names: {0F} counts as the widest district name of
all the boards, {10} as the widest shop name (or building, the ARM9 table
at 0x020B69B0), {36} as the widest board name, {45} as the widest dress-up item name (the ARM9 table at 0x020B81BC), {44} as the widest short
character name and {0C} {0D} as the widest full one (the ARM9 table at
0x020B47E4; a player's own name, 4 characters, counts as 44 px), each in
English where it is translated and in Japanese where not.
Also reported: characters the font has no glyph for, and control codes that
differ from the Japanese message (arguments included) (a missing {48} page break or a lost
placeholder is a bug; an added or removed {01} newline is fine).  A message
file's limits.cfg line may end in lines=<n>, the most lines its window shows
(a final {01} with nothing after it starts no line), and then marker=<px>: the
most the window's last line may hold, where the page marker is drawn.  It
may also end in arrow=<px>: the most a line that waits for a button ({48})
may hold, where the window draws its arrow after the line's text.

english/text/strings/<module>.txt (inserted words, english/tools/strings.py)
are checked the same way; their limits.cfg ranges are RAM addresses in hex,
the first matching line for each font applies (a name may be checked against
several).  The board overlays' names (english/tools/boardnames.py) are checked
by kind instead, against the "board <kind>" lines: name, district (the full
form), district-short (the form the narrow tables draw: the short form of
"<full>|<short>", else the full one) and shop.  A district name may have at
most 16 characters,
and a printf conversion (%ld) counts as four digits (the panels' numbers
are at most 2000).
"""
import argparse, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.dirname(HERE)
ROOT = os.path.dirname(ENG)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import msgtool, font12, font10, strings, boardnames as boards  # noqa: E402

# px assumed for text that a control code inserts
PLACEHOLDER = {0x0C: 64, 0x0D: 64, 0x44: 64, 0x0F: 64, 0x10: 72, 0x2D: 72, 0x24: 72,
               0x36: 96, 0x39: 96, 0x0B: 96, 0x41: 72, 0x43: 72, 0x45: 72, 0x47: 72,
               # Monster Colosseum damage: the monsters' attack values (the records at
               # ov23 0x02255E40, +0x18) are at most 72, so 4 digits is ample
               0x42: 28}
# a district name reaches a swprintf("%ls") into a 17-character buffer
# (EtcKabukaPanel_UpdateTexts)
MAX_DISTRICT = 16
# arm9: the square names {10} inserts for a square that is not a shop
SQUARE_LABELS = 0x020B69B0
# arm9: the Monster Colosseum's monster names ({41}) and spell names ({43})
MONSTERS, SPELLS = 0x020B8180, 0x020B81B0
# arm9: the characters (0x20 bytes each): +4 the short name ({44}), +0xE the
# full name ({0C} {0D}); a player's own name has at most 4 characters, as wide
# as 4 of the widest glyph
CHARAS, NCHARAS = 0x020B47E4, 25
# arm9: the dress-up items' names ({45}; the lists draw avaterPartsName's)
PARTS, NPARTS = 0x020B81BC, 186
OWN_NAME = 44
NUMBER = 40   # any other inserting code: a number of up to 5 digits
SILENT = {0x00, 0x01, 0x48, 0x4A, 0x3A, 0x3B, 0x3C, 0x3D, 0x3E} | set(range(0x02, 0x0B)) | {0x4B}

def load_limits(path):
    """{file: [(lo, hi, px, font)]}; font is None (12-pixel message font), 'fixed10' or 'bg'.
    The pseudo-file 'board' has (kind, px, font); 'lines' is {file: [(lo, hi, most lines)]}
    and the marker=<px> limit of the last line (or None), from the optional
    lines=<n> and marker=<px> words of a message file's line; 'arrow' is
    {file: [(lo, hi, px)]}, from the optional arrow=<px> word."""
    lim = {}
    lines = lim.setdefault('lines', {})
    arrows = lim.setdefault('arrow', {})
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.split('#', 1)[0].split()
        if not line: continue
        nl = [t for t in line if t.startswith('lines=')]
        mk = [t for t in line if t.startswith('marker=')]
        ar = [t for t in line if t.startswith('arrow=')]
        line = [t for t in line if not t.startswith(('lines=', 'marker=', 'arrow='))]
        if mk and not nl: sys.exit('%s:%d: marker= needs lines=' % (path, n))
        f, rng, px = line[0], line[1], line[-1]
        if nl:
            if not f.startswith('msg/'): sys.exit('%s:%d: lines= is for message files' % (path, n))
            lo, _, hi = rng.partition('-')
            lines.setdefault(f, []).append((0 if lo == '*' else int(lo), 1 << 40 if lo == '*' else int(hi or lo),
                                            int(nl[0][6:]), int(mk[0][7:]) if mk else None))
        if ar:
            if not f.startswith('msg/'): sys.exit('%s:%d: arrow= is for message files' % (path, n))
            lo, _, hi = rng.partition('-')
            arrows.setdefault(f, []).append((0 if lo == '*' else int(lo), 1 << 40 if lo == '*' else int(hi or lo),
                                             int(ar[0][6:])))
        font = line[2] if len(line) == 4 else None
        if font not in (None, 'fixed10', 'bg'): sys.exit('%s:%d: unknown font %s' % (path, n, font))
        if f == 'board':
            lim.setdefault(f, []).append((rng, int(px), font)); continue
        lo, _, hi = rng.partition('-')
        base = 16 if f.startswith('strings/') else 10
        lim.setdefault(f, []).append((0 if lo == '*' else int(lo, base),
                                      1 << 40 if lo == '*' else int(hi or lo, base), int(px), font))
    return lim

def widths(arm9):
    glyphs = font12.parse(os.path.join(ENG, 'font', 'latin12.txt'))
    d = font12.patch(arm9, glyphs)
    g10 = font10.parse(os.path.join(ENG, 'font', 'latin10.txt'))
    adv10 = {c: g['adv'] for c, g in g10.items()}
    return (lambda code: d[font12.WIDTHS + code - 0x80]), (lambda code: adv10.get(code, 10))

def line_width(line, inv, gw, missing, font=None, ph=None):
    """font: None (message windows: a gap column before each glyph), 'fixed10' or 'bg'"""
    w = 1 if font == 'fixed10' else 0     # 10x10 glyphs: the last one's outline column
    def glyph(code):
        if font == 'fixed10': return gw[1](code)
        return gw[0](code) + (0 if font == 'bg' else 1)
    for m in re.finditer(r'\{([0-9A-F]{2})(?::[0-9A-F]{4})?\}|\[([0-9A-F]{3})\]|%l?d|.', line):
        if m.group(0).startswith('%') and len(m.group(0)) > 1:
            w += 4 * max(glyph(c) for c in range(0x140, 0x14A)); continue   # widest of '0'-'9'
        if m.group(1):
            c = int(m.group(1), 16)
            if c not in SILENT: w += (ph or {}).get(c, PLACEHOLDER.get(c, NUMBER))
            continue
        code = int(m.group(2), 16) if m.group(2) else inv.get(m.group(0))
        if code is None: missing.add(m.group(0)); continue
        w += glyph(code)
    return w

def placeholders(extract, bd, text_dir, inv, gw):
    """{code: px} for {0F} {10} {36} {41} {43} {44} {45} {0C} {0D}: the widest name each can insert, in a message window"""
    tr = {}
    for mod in [*bd, 'arm9']:
        p = os.path.join(text_dir, 'strings', mod + '.txt')
        if os.path.exists(p):
            for addr, text, *_ in strings.load(p): tr[(mod, addr)] = text.partition('|')[0]
    def name(mod, d, base, addr):
        return tr.get((mod, addr)) or boards.u16z(d, addr - base)
    width = lambda t: line_width(t, inv, gw, set())
    out = {0x0F: 0, 0x10: 0, 0x36: 0}
    for mod, b in bd.items():
        nm = lambda addr: name(mod, b['data'], b['base'], addr)
        out[0x36] = max(out[0x36], width(nm(b['name'])))
        out[0x0F] = max([out[0x0F]] + [width(nm(p)) for p in b['districts']])
        out[0x10] = max([out[0x10]] + [width(nm(p)) for p in b['shops']])
    a9 = open(os.path.join(extract, 'arm9.bin'), 'rb').read()
    # {41} {43}: the Monster Colosseum's monsters and spells (pointer tables)
    for code, table, n in ((0x41, MONSTERS, 12), (0x43, SPELLS, 3)):
        out[code] = max(width(name('arm9', a9, 0x02000000,
                                   struct.unpack_from('<I', a9, table - 0x02000000 + 4 * i)[0]))
                        for i in range(n))
    # {45}: a dress-up item's name (MsgCC45_InsertTableString: the ARM9 table)
    out[0x45] = max(width(name('arm9', a9, 0x02000000,
                               struct.unpack_from('<I', a9, PARTS - 0x02000000 + 4 * i)[0]))
                    for i in range(NPARTS))
    for code, off in ((0x44, 4), (0x0C, 0xE), (0x0D, 0xE)):
        out[code] = max([OWN_NAME] + [width(name('arm9', a9, 0x02000000, CHARAS + 0x20 * i + off))
                                      for i in range(NCHARAS)])
    for i in range(8):
        p = struct.unpack_from('<I', a9, SQUARE_LABELS - 0x02000000 + 4 * i)[0]
        out[0x10] = max(out[0x10], width(name('arm9', a9, 0x02000000, p)))
    return out

def codes(text):
    """the control codes but {01}, with their arguments ({3A:0005}, a talk balloon's expression)"""
    return [c for c in re.findall(r'\{([0-9A-F]{2}(?::[0-9A-F]{4})?)\}', text) if c != '01']

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--extract', default=os.path.join(ROOT, 'build', 'extract'))
    ap.add_argument('files', nargs='*')
    a = ap.parse_args()
    cm = msgtool.load_charmap()
    inv = dict(msgtool._canon(cm))
    inv.update({ch: c for c, ch in msgtool.load_alias(os.path.join(ENG, 'font', 'charmap_en.txt')).items()})
    gw = widths(open(os.path.join(a.extract, 'arm9.bin'), 'rb').read())
    limits = load_limits(os.path.join(ENG, 'text', 'limits.cfg'))
    text_dir = os.path.join(ENG, 'text')
    files = a.files or sorted(os.path.join(dp, f) for dp, _, fs in os.walk(text_dir) for f in fs if f.endswith('.txt'))
    bd = boards.load(a.extract)
    ph = placeholders(a.extract, bd, text_dir, inv, gw)
    bad = 0
    def check(rel, addr, text, lims):
        """lims: [(px, font)]"""
        nonlocal bad
        for lim, font in lims:
            missing = set()
            w = max(line_width(t, inv, gw, missing, font) for t in text.split('\\n'))   # strings.py's line break
            if missing:
                print('%s %08X: no glyph for %s' % (rel, addr, ' '.join(sorted(missing)))); bad += 1
            if w > lim:
                print('%s %08X: %d px > %d%s: %s' % (rel, addr, w, lim, {'fixed10': ' (10x10)', 'bg': ' (bg)'}.get(font, ''), text))
                bad += 1
    for path in files:
        rel = os.path.relpath(path, text_dir)[:-4]
        if rel.startswith('strings' + os.sep):
            rel = rel.replace(os.sep, '/')
            mod = rel.split('/')[1]
            for addr, text, n, kind, _ in strings.load(path):
                field = kind == '@'
                full, _, short = text.partition('|')
                k = boards.kind(bd, mod, addr)
                if mod in bd:
                    if not k:
                        print('%s %08X: not a board, district or shop name in the board data' % (rel, addr)); bad += 1; continue
                    if field != (k in ('name', 'district')):
                        print('%s %08X: a %s name is %s' % (rel, addr, k, 'a field: write @%08X' % addr if not field
                                                              else 'found through pointers: write %08X' % addr)); bad += 1
                    if short and k != 'district':
                        print('%s %08X: only a district name has a short form' % (rel, addr)); bad += 1
                    if k == 'district' and len(full) > MAX_DISTRICT:
                        print('%s %08X: %d characters > %d: %s' % (rel, addr, len(full), MAX_DISTRICT, full)); bad += 1
                    sel = lambda kk: [(px, f) for kd, px, f in limits.get('board', []) if kd == kk]
                    check(rel, addr, full, sel(k))
                    if k == 'district': check(rel, addr, short or full, sel('district-short'))
                    continue
                if short:
                    print('%s %08X: only a district name has a short form' % (rel, addr)); bad += 1
                # a name can be drawn with several fonts: the first matching line of each applies
                found = {}
                for lo, hi, px, f in limits.get(rel, []):
                    if lo <= addr <= hi and f not in found: found[f] = px
                if not found:
                    print('%s %08X: no limit in limits.cfg' % (rel, addr)); bad += 1; continue
                check(rel, addr, text, [(px, f) for f, px in found.items()])
            continue
        orig = msgtool.parse(open(os.path.join(a.extract, 'files', rel + '.itms'), 'rb').read())
        for k, text in sorted(msgtool.read_script(path).items()):
            jp = msgtool.decode(orig[k], cm)
            if codes(text) != codes(jp):
                print('%s #%d: control codes %s, Japanese has %s' % (rel, k, codes(text), codes(jp))); bad += 1
            lim, pitch = next(((px, p) for lo, hi, px, p in limits.get(rel, []) if lo <= k <= hi), (None, None))
            if lim is None:
                print('%s #%d: no limit in limits.cfg' % (rel, k)); bad += 1; continue
            segs = text.rstrip('\n').split('{01}')
            if len(segs) > 1 and not segs[-1].strip('\n'): segs = segs[:-1]   # a final {01} starts no line
            most, mark = next(((m, mk) for lo, hi, m, mk in limits['lines'].get(rel, []) if lo <= k <= hi), (None, None))
            if most is not None and len(segs) > most:
                print('%s #%d: %d lines > %d' % (rel, k, len(segs), most)); bad += 1
            if mark is not None and len(segs) >= most:
                w = line_width(segs[most - 1].strip('\n'), inv, gw, set(), pitch, ph)
                if w > mark:
                    print('%s #%d: line %d is %d px > %d (the page marker): %s' % (rel, k, most, w, mark, segs[most - 1].strip())); bad += 1
            arrow = next((px for lo, hi, px in limits['arrow'].get(rel, []) if lo <= k <= hi), None)
            for i, sg in enumerate(segs):
                if arrow is None or '{48}' not in sg: continue
                w = line_width(sg.strip('\n'), inv, gw, set(), pitch, ph)
                if w > arrow:
                    print('%s #%d: line %d is %d px > %d (the arrow): %s' % (rel, k, i + 1, w, arrow, sg.strip())); bad += 1
            for ln in text.split('{01}'):
                missing = set()
                w = line_width(ln.strip('\n'), inv, gw, missing, pitch, ph)
                if missing:
                    print('%s #%d: no glyph for %s' % (rel, k, ' '.join(sorted(missing)))); bad += 1
                if w > lim:
                    print('%s #%d: %d px > %d: %s' % (rel, k, w, lim, ln.strip())); bad += 1
    print('%d problem(s)' % bad)
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
