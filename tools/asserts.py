#!/usr/bin/env python3
"""List __msl_assertion_failed call sites per function: condition, file, line.

Usage: tools/asserts.py [file-substring]
Reads the generated asm/arm9 sources and the extracted ARM9 binary.
"""
import glob, re, sys

BASE = 0x02000000
bin9 = open('build/extract/arm9.bin', 'rb').read()

def cstr(addr):
    o = addr - BASE
    if not (0 <= o < len(bin9)):
        return None
    e = bin9.find(b'\0', o)
    try:
        return bin9[o:e].decode('ascii')
    except UnicodeDecodeError:
        return None

words, funcs = {}, []
cur = None
for f in sorted(glob.glob('asm/arm9/main_*.s')):
    lines = open(f).read().split('\n')
    for i, line in enumerate(lines):
        m = re.match(r'(data_[0-9A-F]+): @', line)
        if m and i + 1 < len(lines):
            w = re.match(r'\s*\.word 0x([0-9A-F]+)', lines[i + 1])
            if w:
                words[m.group(1)] = int(w.group(1), 16)
    for line in lines:
        m = re.match(r'(\w+): @ 0x([0-9A-F]+)', line)
        if m and not m.group(1).startswith('data_'):
            cur = [m.group(1), int(m.group(2), 16), []]
            funcs.append(cur)
        elif cur is not None:
            cur[2].append(line.strip())

want = sys.argv[1] if len(sys.argv) > 1 else ''
for name, addr, body in funcs:
    hits = []
    for i, l in enumerate(body):
        if l == 'bl __msl_assertion_failed':
            regs = {}
            for p in reversed(body[max(0, i - 12):i]):
                m = re.match(r'(?:ldr|mov)\w* (r[0-3]), (?:(data_[0-9A-F]+)|#(0x[0-9a-f]+|\d+))$', p)
                if m and m.group(1) not in regs:
                    regs[m.group(1)] = words.get(m.group(2)) if m.group(2) else int(m.group(3), 0)
            cond = cstr(regs['r0']) if regs.get('r0') else None
            fil = cstr(regs['r1']) if regs.get('r1') else None
            hits.append((cond, fil, regs.get('r3')))
    if hits and any(want in (h[1] or '') for h in hits):
        for c, fl, ln in hits:
            print('%08X %-28s %s:%s  %s' % (addr, name, fl, ln, c))
