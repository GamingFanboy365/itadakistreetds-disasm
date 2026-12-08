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

Inserted text (names, numbers) has no fixed width; each control code that
inserts some counts as the width in PLACEHOLDER below, a generous guess.
Also reported: characters the font has no glyph for, and control codes that
differ from the Japanese message (a missing {48} page break or a lost
placeholder is a bug; an added or removed {01} newline is fine).

english/text/strings/<module>.txt (inserted words, english/tools/strings.py)
are checked the same way; their limits.cfg ranges are RAM addresses in hex,
and a printf conversion (%ld) counts as four digits (the panels' numbers
are at most 2000).
"""
import argparse, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.dirname(HERE)
ROOT = os.path.dirname(ENG)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import msgtool, font12, font10, strings  # noqa: E402

# px assumed for text that a control code inserts
PLACEHOLDER = {0x0C: 64, 0x0D: 64, 0x44: 64, 0x0F: 64, 0x10: 72, 0x2D: 72, 0x24: 72,
               0x36: 96, 0x39: 96, 0x0B: 96, 0x41: 72, 0x43: 72, 0x45: 72, 0x47: 72}
NUMBER = 40   # any other inserting code: a number of up to 5 digits
SILENT = {0x00, 0x01, 0x48, 0x4A, 0x3A, 0x3B, 0x3C, 0x3D, 0x3E} | set(range(0x02, 0x0B)) | {0x4B}

def load_limits(path):
    lim = {}
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.split('#', 1)[0].split()
        if not line: continue
        f, rng, px = line[0], line[1], line[-1]
        pitch = len(line) == 4 and line[2] == 'fixed10'
        lo, _, hi = rng.partition('-')
        base = 16 if f.startswith('strings/') else 10
        lim.setdefault(f, []).append((0 if lo == '*' else int(lo, base),
                                      1 << 40 if lo == '*' else int(hi or lo, base), int(px), pitch))
    return lim

def widths(arm9):
    glyphs = font12.parse(os.path.join(ENG, 'font', 'latin12.txt'))
    d = font12.patch(arm9, glyphs)
    g10 = font10.parse(os.path.join(ENG, 'font', 'latin10.txt'))
    adv10 = {c: g['adv'] for c, g in g10.items()}
    return (lambda code: d[font12.WIDTHS + code - 0x80]), (lambda code: adv10.get(code, 10))

def line_width(line, inv, gw, missing, fixed=False):
    w = 1 if fixed else 0     # 10x10 glyphs: the last one's outline column
    for m in re.finditer(r'\{([0-9A-F]{2})(?::[0-9A-F]{4})?\}|\[([0-9A-F]{3})\]|%l?d|.', line):
        if m.group(0).startswith('%') and len(m.group(0)) > 1:
            dw = max(gw[1](c) if fixed else 1 + gw[0](c) for c in range(0x140, 0x14A))   # widest of '0'-'9'
            w += 4 * dw; continue
        if m.group(1):
            c = int(m.group(1), 16)
            if c not in SILENT: w += PLACEHOLDER.get(c, NUMBER)
            continue
        code = int(m.group(2), 16) if m.group(2) else inv.get(m.group(0))
        if code is None: missing.add(m.group(0)); continue
        w += gw[1](code) if fixed else 1 + gw[0](code)
    return w

def codes(text):
    return [c for c in re.findall(r'\{([0-9A-F]{2})', text) if c != '01']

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
    bad = 0
    for path in files:
        rel = os.path.relpath(path, text_dir)[:-4]
        if rel.startswith('strings' + os.sep):
            rel = rel.replace(os.sep, '/')
            for addr, text, n in strings.load(path):
                lim, pitch = next(((px, p) for lo, hi, px, p in limits.get(rel, []) if lo <= addr <= hi), (None, False))
                if lim is None:
                    print('%s %08X: no limit in limits.cfg' % (rel, addr)); bad += 1; continue
                missing = set()
                w = line_width(text, inv, gw, missing, pitch)
                if missing:
                    print('%s %08X: no glyph for %s' % (rel, addr, ' '.join(sorted(missing)))); bad += 1
                if w > lim:
                    print('%s %08X: %d px > %d: %s' % (rel, addr, w, lim, text)); bad += 1
            continue
        orig = msgtool.parse(open(os.path.join(a.extract, 'files', rel + '.itms'), 'rb').read())
        for k, text in sorted(msgtool.read_script(path).items()):
            jp = msgtool.decode(orig[k], cm)
            if codes(text) != codes(jp):
                print('%s #%d: control codes %s, Japanese has %s' % (rel, k, codes(text), codes(jp))); bad += 1
            lim, pitch = next(((px, p) for lo, hi, px, p in limits.get(rel, []) if lo <= k <= hi), (None, False))
            if lim is None:
                print('%s #%d: no limit in limits.cfg' % (rel, k)); bad += 1; continue
            for ln in text.split('{01}'):
                missing = set()
                w = line_width(ln.strip('\n'), inv, gw, missing, pitch)
                if missing:
                    print('%s #%d: no glyph for %s' % (rel, k, ' '.join(sorted(missing)))); bad += 1
                if w > lim:
                    print('%s #%d: %d px > %d: %s' % (rel, k, w, lim, ln.strip())); bad += 1
    print('%d problem(s)' % bad)
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
