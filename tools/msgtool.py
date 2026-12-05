#!/usr/bin/env python3
"""Dump / rebuild Itadaki Street DS .itms message files.

usage: msgtool.py dump <file.itms> [<out.txt>]
       msgtool.py dumpall <files_dir> <out_dir>

Text format: one message per block, "#### <index>" header line, then the text.
Control codes are written {XX} (hex) or {XX:YYYY} for codes with an argument;
{01} is shown as a line break after it.
"""
import os, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARG_CODES = {0x3A, 0x3B, 0x3C, 0x3D}   # take one u16 argument (func_02050E88)

def load_charmap(path=os.path.join(ROOT, 'config', 'charmap.txt')):
    cm = {}
    for line in open(path, encoding='utf-8'):
        if line.startswith('#') or not line.strip(): continue
        parts = line.rstrip('\n').split(' ')   # not split(): U+3000 is a character here
        cm[int(parts[0], 16)] = parts[1]
    return cm

def table_width(d):
    """2 for system message files, 4 for the character-talk files.

    Both start with 'itms', u16 count, then count+1 start offsets beginning at
    offset 6 (the first is always 0); offsets are relative to the end of the
    table.  Character files use u32 offsets."""
    n = struct.unpack_from('<H', d, 4)[0]
    if len(d) >= 6 + 4 * (n + 1):
        t = struct.unpack_from('<%dI' % (n + 1), d, 6)
        if t[0] == 0 and all(t[i] <= t[i + 1] for i in range(n)) and 6 + 4 * (n + 1) + t[-1] == len(d):
            return 4
    return 2

def parse(d):
    assert d[:4] == b'itms', 'not an itms file'
    n = struct.unpack_from('<H', d, 4)[0]
    w = table_width(d)
    t = struct.unpack_from('<%d%s' % (n + 1, 'I' if w == 4 else 'H'), d, 6)
    base = 6 + w * (n + 1)
    return [struct.unpack_from('<%dH' % ((t[i + 1] - t[i]) // 2), d, base + t[i]) for i in range(n)]

def decode(codes, cm):
    s, i = [], 0
    while i < len(codes):
        c = codes[i]; i += 1
        if c == 0: break
        if c < 0x80:
            if c in ARG_CODES and i < len(codes):
                s.append('{%02X:%04X}' % (c, codes[i])); i += 1
            elif c == 0x01:
                s.append('{01}\n')
            else:
                s.append('{%02X}' % c)
        else:
            ch = cm.get(c)
            s.append(ch if ch and ch not in ('_', '〓') else '[%03X]' % c)
    if i < len(codes): s.append('{TRAIL:%s}' % ' '.join('%04X' % x for x in codes[i:]))
    return ''.join(s)

def dump(path, cm):
    msgs = parse(open(path, 'rb').read())
    return ''.join('#### %d\n%s\n\n' % (k, decode(m, cm)) for k, m in enumerate(msgs))

if __name__ == '__main__':
    cm = load_charmap()
    if sys.argv[1] == 'dump':
        t = dump(sys.argv[2], cm)
        if len(sys.argv) > 3: open(sys.argv[3], 'w', encoding='utf-8').write(t)
        else: sys.stdout.write(t)
    elif sys.argv[1] == 'dumpall':
        for dp, dn, fns in os.walk(sys.argv[2]):
            for f in fns:
                if f.endswith('.itms'):
                    rel = os.path.relpath(os.path.join(dp, f), sys.argv[2])
                    o = os.path.join(sys.argv[3], rel[:-5] + '.txt')
                    os.makedirs(os.path.dirname(o), exist_ok=True)
                    open(o, 'w', encoding='utf-8').write(dump(os.path.join(dp, f), cm))
