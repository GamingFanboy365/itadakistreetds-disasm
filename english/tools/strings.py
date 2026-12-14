#!/usr/bin/env python3
"""Inserted words: the UTF-16 strings kept in the ARM9 binary and the overlays.

Names such as the square titles (ぎんこう), the buildings of a vacant plot and
the shop grades are not in the .itms message files: they are UTF-16 strings in
the code modules, found through pointers.  english/text/strings/<module>.txt
(arm9.txt, ov01.txt, ...) translates them, one per line:

    <address> <text>
    @<address> <text>      (a field of a structure, see below)
    @<address>/<size> <text>  (a field of a known size)
    *<address> <text>      (one pointer word, see below)

<address> is the RAM address of the Japanese string (8 hex digits).  The text
runs to the end of the line, or to two or more spaces and a `#` (a note, such
as the Japanese); `#` starts a comment line; `\\n` is a line break.  ASCII
punctuation is turned into the full-width characters the game's UTF-16 to
glyph table knows (ASCII other than letters, digits, space, + and - would draw as '－').  A
printf conversion (%ld, %d, %ls, %02ld) stays ASCII: some lines go through
swprintf, and each line must have the conversions its Japanese has, in order.

usage:
  strings.py dump <module> [--extract d] [--all]   list the module's strings
  strings.py apply <extract_dir> <arm9_in> <arm9_out> <overlay_out_dir> [--resident code.bin]
                    [--overlays <dir>]   (overlays already patched, e.g. by hacks.py;
                                          the others are read from <extract_dir>)

apply writes every translation that fits over the Japanese string (the rest of
the old string is zeroed).  A longer one is moved to a block that a third
autoload entry copies to the start of the main arena (0x02256FE0, after the
largest overlay) when the game boots; every pointer word to the old string is
pointed at the copy, and the arena start (data_020089F0, returned by
OS_GetInitArenaLo) moves past the block.  The ARM9 binary grows by the block,
so ndsbuild.py moves the overlay table and files it now covers.  A string
moved out of an overlay is looked up in that overlay only (the board overlays
share one load address).

A string that is a field of a structure, read where it is (a district's or
a board's name in the board data), is written "@<address> <text>".  When the
English does not fit, the field gets U+E000 and the address of the English
in the block (4 characters; zero bytes padding the field may be used), and
english/hacks/strptr.s makes the text routines follow it.  The address's
low half is kept from being 0, which would end the field's string early.
A district name can have a short form for the narrow tables, written
"@<address> <full>|<short>": the marker then holds both addresses (6
characters, U+E000 full-low full-high short-low short-high 0), and the hooks
of english/hacks/strptr.s on the tables' text calls draw the short one.
Pointers are never followed for a field: the board data's pointer to its
district table holds the same address as the first district's name.

A field whose size is known from the code that reads it is written
"@<address>/<size>", <size> in characters with the terminator: the text is
written in place, however long the Japanese, and the rest of the field
zeroed.  The field must hold one string and zeros (the tarot parchment's
lines in ov22: 24 characters each, copied by TarotCaption_SetCard).

A pointer word that should name new text, without touching the string it
names now or any other pointer to that string, is written "*<address>
<text>", <address> being the word's.  The text always goes to the block
(identical texts share one copy).  This is for tables whose strings are
also named by other words that are not string pointers (a structure's base
in ov01 holds the address of the first name of a table), for a table entry
that shares an empty string with other entries (the map select's second
lines), and for a string with no zero character before it.

--resident puts code linked at 0x02256FE0 (from
english/tools/font10.py) at the start of the block, before the strings.
"""
import argparse, json, os, re, struct, sys

ARM9_BASE = 0x02000000
PARAMS = 0xB64              # module params: autoload list, list end, autoload start, ...
ARENA_LO = 0x020089F0       # data_020089F0: OS_GetInitArenaLo(main)
ARENA_LO_JP = 0x02256FE0
MARK = 0xE000               # U+E000 + address: a long name in a short field (english/hacks/strptr.s)

# ASCII -> the full-width code points in Font_Utf16ToGlyph's table (0x020B7898)
FULL = {'!': 0xFF01, '?': 0xFF1F, '.': 0xFF0E, ',': 0xFF0C, "'": 0x2019, '"': 0x201D,
        ':': 0xFF1A, ';': 0xFF1B, '%': 0xFF05, '&': 0xFF06, '/': 0xFF0F, '(': 0xFF08,
        ')': 0xFF09, '=': 0xFF1D, '<': 0xFF1C, '>': 0xFF1E, '_': 0xFF3F}

# A printf conversion: % [flags] [width] [l] d/s (the game's swprintf formats
# use %ld, %d, %ls and %02ld).
CONV = re.compile(r'%[-+ 0#]*[0-9]*l?[ds]')

def convs(b):
    """The ASCII printf conversions of a UTF-16LE string (to its terminator)."""
    t = b.decode('utf-16-le', 'replace').split('\0', 1)[0]
    return CONV.findall(t)

def encode(text):
    out = []
    text = text.replace('\\n', '\n')         # "\n" in a line: a line break
    for i, c in enumerate(text):
        if c == '%' and CONV.match(text, i): out.append(ord(c))
        elif c == '\n': out.append(0x0A)
        elif c in FULL: out.append(FULL[c])
        elif c.isascii() and not (c.isalnum() or c in ' +-'):
            raise ValueError('no glyph for %r' % c)
        else: out.append(ord(c))
    return b''.join(struct.pack('<H', u) for u in out) + b'\0\0'

def modules(extract):
    L = json.load(open(os.path.join(extract, 'layout.json')))
    m = {'arm9': (ARM9_BASE, os.path.join(extract, 'arm9.bin'))}
    for o in L['overlays']:
        m['ov%02d' % o['id']] = (o['ram'], os.path.join(extract, 'overlay', 'overlay_%04d.bin' % o['id']))
    return m

def read_u16z(d, off):
    end = off
    while end + 1 < len(d) and d[end:end+2] != b'\0\0': end += 2
    return end - off          # bytes, without the terminator

def pointers(d, base, addr):
    return [i for i in range(0, len(d) - 3, 4) if struct.unpack_from('<I', d, i)[0] == addr]

def load(path):
    """[(address, text, line, kind, size)]: kind is '@' (a field), '*' (a pointer word) or '';
    size is a field's size in characters ("@<address>/<size>"), else None"""
    out = []
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.rstrip('\n')
        if not line.strip() or line.startswith('#'): continue
        a, _, t = line.partition(' ')
        t = re.split(r'\s{2,}#', t)[0].rstrip()      # "<text>   # <note>"
        kind = a[0] if a[:1] in ('@', '*') else ''
        a, _, size = a[len(kind):].partition('/')
        if size and kind != '@': sys.exit('%s:%d: only a field (@) has a size' % (path, n))
        try: out.append((int(a, 16), t, n, kind, int(size) if size else None))
        except ValueError: sys.exit('%s:%d: no address' % (path, n))
    return out

def dump(a):
    base, path = modules(a.extract)[a.module]
    d = open(path, 'rb').read()
    i = 0
    while i < len(d) - 2:
        n = read_u16z(d, i)
        s = d[i:i+n].decode('utf-16-le', 'replace') if n else ''
        ok = all(0x20 <= ord(c) < 0x7F or 0x3000 <= ord(c) <= 0x30FF or 0x4E00 <= ord(c) <= 0x9FFF
                 or 0xFF01 <= ord(c) <= 0xFFE5 or c in '\n×÷’”' for c in s)
        asc = sum(1 for c in s if not 0x3000 <= ord(c) <= 0x30FF
                  and all(0x20 <= b < 0x7F for b in c.encode('utf-16-le')))
        if (n and ok and (i == 0 or d[i-2:i] == b'\0\0') and (asc < len(s) or len(s) <= 3)
                and any(ord(c) >= 0x3000 for c in s) and (a.all or pointers(d, base, base + i))):
            print('%08X %s' % (base + i, s)); i += n + 2
        else: i += 2

def apply(a):
    mods = modules(a.extract)
    def src(p):
        q = os.path.join(a.overlays, os.path.basename(p)) if a.overlays else None
        return q if q and os.path.exists(q) else p
    data = {k: bytearray(open(src(p), 'rb').read()) for k, (_, p) in mods.items()}
    data['arm9'] = bytearray(open(a.arm9_in, 'rb').read())
    tdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'text', 'strings')
    arena = struct.unpack_from('<I', data['arm9'], ARENA_LO - ARM9_BASE)[0]
    if arena != ARENA_LO_JP:
        sys.exit('arm9: arena start is %08X, expected %08X' % (arena, ARENA_LO_JP))
    block = bytearray(open(a.resident, 'rb').read() if a.resident else b'')
    block += bytes(-len(block) % 4); code = len(block)
    moved = inplace = marked = slots = 0
    shared = {}
    def put(b):
        nonlocal block
        if (ARENA_LO_JP + len(block)) & 0xFFFF == 0: block += bytes(4)   # see MARK
        at = ARENA_LO_JP + len(block)
        block += b + bytes(-len(b) % 4)
        return at
    for fn in sorted(os.listdir(tdir)) if os.path.isdir(tdir) else []:
        if not fn.endswith('.txt'): continue
        mod = fn[:-4]
        if mod not in mods: sys.exit('%s: no module %s' % (fn, mod))
        base = mods[mod][0]; d = data[mod]
        for addr, text, n, kind, size in load(os.path.join(tdir, fn)):
            where = '%s:%d' % (fn, n)
            off = addr - base
            field = kind == '@'
            if kind == '*':
                if not (0 <= off <= len(d) - 4) or off % 4:
                    sys.exit('%s: %08X is not a word in %s' % (where, addr, mod))
                old = struct.unpack_from('<I', d, off)[0]
                if not base <= old < base + len(d) or old % 2:
                    sys.exit('%s: the word at %08X (%08X) does not point at a string in %s' % (where, addr, old, mod))
                try: new = encode(text)
                except ValueError as e: sys.exit('%s: %s' % (where, e))
                jp = bytes(d[old - base:old - base + read_u16z(d, old - base) + 2])
                if convs(new) != convs(jp):
                    sys.exit('%s: conversions %s, the Japanese has %s' % (where, convs(new), convs(jp)))
                if new not in shared: shared[new] = put(new)
                struct.pack_into('<I', d, off, shared[new]); slots += 1
                continue
            if size:
                # a field of a known size: written in place, the rest of it zeroed
                if not (0 <= off <= len(d) - 2 * size): sys.exit('%s: %08X is not in %s' % (where, addr, mod))
                old = read_u16z(d, off) + 2
                if old > 2 * size or any(d[off+old:off+2*size]):
                    sys.exit('%s: the %d characters at %08X are not one string and zeros' % (where, size, addr))
                try: new = encode(text)
                except ValueError as e: sys.exit('%s: %s' % (where, e))
                if convs(new) != convs(bytes(d[off:off+old])):
                    sys.exit('%s: conversions %s, the Japanese has %s' % (where, convs(new), convs(bytes(d[off:off+old]))))
                if len(new) > 2 * size:
                    sys.exit('%s: %d characters > %d (with the terminator)' % (where, len(new) // 2, size))
                d[off:off+2*size] = new + bytes(2 * size - len(new)); inplace += 1
                continue
            if not (0 <= off < len(d)) or (off and d[off-2:off] != b'\0\0'):
                sys.exit('%s: %08X is not the start of a string in %s' % (where, addr, mod))
            room = read_u16z(d, off) + 2
            full, _, short = text.partition('|') if field else (text, '', '')
            try: new, alt = encode(full), encode(short) if short else None
            except ValueError as e: sys.exit('%s: %s' % (where, e))
            if convs(new) != convs(bytes(d[off:off+room])):
                sys.exit('%s: conversions %s, the Japanese has %s' % (where, convs(new), convs(bytes(d[off:off+room]))))
            if len(new) <= room and not alt:
                d[off:off+room] = new + bytes(room - len(new)); inplace += 1
                continue
            dest = put(new); moved += 1
            if field:
                # a field of a structure: the marker and the address(es) (strptr.s)
                mark = [MARK, dest & 0xFFFF, dest >> 16]
                if alt:
                    sa = put(alt); mark += [sa & 0xFFFF, sa >> 16]
                mark.append(0)
                need = 2 * len(mark)
                w = room
                while w < need and off + w + 2 <= len(d) and d[off+w:off+w+2] == b'\0\0': w += 2
                if w < need:
                    sys.exit('%s: no room for the %d-character marker at %08X' % (where, len(mark), addr))
                d[off:off+w] = struct.pack('<%dH' % len(mark), *mark) + bytes(w - need)
                marked += 1
            else:
                # an ARM9 string can be named by any module; an overlay string only by its own
                scope = list(data) if mod == 'arm9' else [mod]
                hits = [(m, i) for m in scope for i in pointers(data[m], mods[m][0], addr)]
                if not hits:
                    sys.exit('%s: %08X is %d characters too long and nothing points at it'
                             ' (write @%08X if it is a field)' % (where, addr, (len(new) - room) // 2, addr))
                for m, i in hits: struct.pack_into('<I', data[m], i, dest)
    a9 = data['arm9']
    if block:
        lst, lst_end, start = struct.unpack_from('<3I', a9, PARAMS)
        lo, le = lst - ARM9_BASE, lst_end - ARM9_BASE
        if le != len(a9): sys.exit('arm9: data after the autoload list')
        entries = a9[lo:le] + struct.pack('<3I', ARENA_LO_JP, len(block), 0)
        a9[lo:] = block + entries
        struct.pack_into('<2I', a9, PARAMS, lst + len(block), lst_end + len(block) + 12)
        struct.pack_into('<I', a9, ARENA_LO - ARM9_BASE, (ARENA_LO_JP + len(block) + 0x1F) & ~0x1F)
    open(a.arm9_out, 'wb').write(a9)
    os.makedirs(a.overlay_out, exist_ok=True)
    for k, (_, p) in mods.items():
        if k != 'arm9': open(os.path.join(a.overlay_out, os.path.basename(p)), 'wb').write(data[k])
    print('strings: %d in place, %d moved (%d of them named by a marker), %d pointer words'
          ' set (%d texts); block of %d bytes (%d of code) at %08X'
          % (inplace, moved, marked, slots, len(shared), len(block), code, ARENA_LO_JP))

def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('dump'); p.add_argument('module'); p.add_argument('--all', action='store_true')
    p.add_argument('--extract', default='build/extract')
    p = sp.add_parser('apply')
    for k in ('extract', 'arm9_in', 'arm9_out', 'overlay_out'): p.add_argument(k)
    p.add_argument('--resident')
    p.add_argument('--overlays')
    a = ap.parse_args()
    dump(a) if a.cmd == 'dump' else apply(a)

if __name__ == '__main__':
    main()
