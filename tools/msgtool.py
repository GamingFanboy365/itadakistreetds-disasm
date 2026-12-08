#!/usr/bin/env python3
"""Dump / rebuild Itadaki Street DS .itms message files.

usage: msgtool.py dump <file.itms> [<out.txt>]
       msgtool.py dumpall <files_dir> <out_dir>
       msgtool.py build <in.txt> <template.itms> <out.itms> [--alias <file>]
       msgtool.py roundtrip <files_dir>          (self-test)

--alias reads extra "<code> <character>" lines (hex code, one character,
same format as config/charmap.txt) that build also accepts, e.g. the English
patch's ASCII space and punctuation (english/font/charmap_en.txt).

Text format: one message per block, "#### <index>" header line, then the text.
Control codes are written {XX} (hex) or {XX:YYYY} for codes with an argument;
{01} is shown as a line break after it.  Glyphs that have no unique
character (ligatures, duplicate or unidentified glyphs) are written [XXX].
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

def load_alias(path):
    """code -> character; the character is everything after the first space."""
    al = {}
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.startswith('#') or not line.strip(): continue
        code, ch = line.split(' ', 1)
        if len(ch) != 1: sys.exit('%s: %r: one character expected' % (path, line))
        al[int(code, 16)] = ch
    return al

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

_CANON = {}
def _canon(cm):
    """char -> code, only for characters that are a single, unique glyph."""
    k = id(cm)
    if k not in _CANON:
        inv = {}
        for c, ch in sorted(cm.items()):
            if len(ch) != 1 or ch in ('_', '〓', '{', '}', '[', ']', '#', '\n'): continue
            inv.setdefault(ch, c)
        _CANON[k] = inv
    return _CANON[k]

def encode(text, cm):
    inv = _canon(cm)
    out, i = [], 0
    while i < len(text):
        ch = text[i]
        if ch == '{':
            j = text.index('}', i); tok = text[i + 1:j]; i = j + 1
            if tok.startswith('TRAIL:'):
                out.append(0); out += [int(x, 16) for x in tok[6:].split()]; return out
            if ':' in tok:
                a, b = tok.split(':'); out += [int(a, 16), int(b, 16)]
            else:
                out.append(int(tok, 16))
                if tok == '01' and text[i:i + 1] == '\n': i += 1
        elif ch == '[':
            j = text.index(']', i); out.append(int(text[i + 1:j], 16)); i = j + 1
        else:
            if ch not in inv: raise ValueError('no glyph for %r in %r' % (ch, text))
            out.append(inv[ch]); i += 1
    out.append(0)
    return out

def read_script(path):
    """Parse a dump back into {index: text}."""
    msgs, cur, buf = {}, None, []
    for line in open(path, encoding='utf-8').read().split('\n'):
        if line.startswith('#### '):
            if cur is not None: msgs[cur] = '\n'.join(buf)
            cur, buf = int(line[5:]), []
        else:
            buf.append(line)
    if cur is not None: msgs[cur] = '\n'.join(buf)
    return {k: (v[:-2] if v.endswith('\n\n') else v.rstrip('\n')) for k, v in msgs.items()}

def build(msgs_codes, width):
    n = len(msgs_codes)
    offs, data = [0], bytearray()
    for m in msgs_codes:
        data += struct.pack('<%dH' % len(m), *m); offs.append(len(data))
    if width == 2 and offs[-1] > 0xFFFF: width = 4
    return b'itms' + struct.pack('<H', n) + struct.pack('<%d%s' % (n + 1, 'I' if width == 4 else 'H'), *offs) + bytes(data)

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
            s.append(ch if ch and _canon(cm).get(ch) == c else '[%03X]' % c)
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
    elif sys.argv[1] == 'build':
        if '--alias' in sys.argv:
            k = sys.argv.index('--alias'); alias = load_alias(sys.argv[k + 1]); del sys.argv[k:k + 2]
            inv = dict(_canon(cm)); inv.update({ch: c for c, ch in alias.items()})
            _CANON[id(cm)] = inv
        msgs = read_script(sys.argv[2])
        tmpl = open(sys.argv[3], 'rb').read()
        orig = parse(tmpl)
        codes = [encode(msgs[k], cm) if k in msgs else list(orig[k]) for k in range(len(orig))]
        open(sys.argv[4], 'wb').write(build(codes, table_width(tmpl)))
    elif sys.argv[1] == 'roundtrip':
        import tempfile
        bad = 0
        for dp, dn, fns in os.walk(sys.argv[2]):
            for f in fns:
                if not f.endswith('.itms'): continue
                d = open(os.path.join(dp, f), 'rb').read()
                with tempfile.NamedTemporaryFile('w', encoding='utf-8', suffix='.txt', delete=False) as t:
                    t.write(dump(os.path.join(dp, f), cm)); tn = t.name
                msgs = read_script(tn); os.remove(tn)
                out = build([encode(msgs[k], cm) for k in range(len(msgs))], table_width(d))
                if out != d: bad += 1; print('MISMATCH', f)
        print('round trip:', 'OK' if not bad else '%d files differ' % bad)
        sys.exit(1 if bad else 0)
    elif sys.argv[1] == 'dumpall':
        for dp, dn, fns in os.walk(sys.argv[2]):
            for f in fns:
                if f.endswith('.itms'):
                    rel = os.path.relpath(os.path.join(dp, f), sys.argv[2])
                    o = os.path.join(sys.argv[3], rel[:-5] + '.txt')
                    os.makedirs(os.path.dirname(o), exist_ok=True)
                    open(o, 'w', encoding='utf-8').write(dump(os.path.join(dp, f), cm))
