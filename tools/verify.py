#!/usr/bin/env python3
"""Assemble + link every module in <asm_dir>, compare with the extracted
binaries and report the first mismatching addresses.

usage: verify.py <extract_dir> <asm_dir> <build_dir> [--fix config/raw_overrides.txt]
With --fix, mismatching instruction addresses are appended to the raw override
list so the next disasm.py run emits them as .inst.
"""
import argparse, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import disasm

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(' '.join(cmd)); print(r.stdout); print(r.stderr[:4000]); return False
    return True

def build_module(asm_dir, build, name, cpu):
    md = os.path.join(asm_dir, name); bd = os.path.join(build, name)
    os.makedirs(bd, exist_ok=True)
    e = os.path.join(build, name + '.elf'); b = os.path.join(build, name + '.bin')
    inc = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'include')
    objs = []
    for fn in open(os.path.join(md, 'files.txt')).read().split():
        o = os.path.join(bd, fn[:-2] + '.o')
        if not run(['arm-none-eabi-as', '-mcpu=' + cpu, '-I', inc, '-I', md, os.path.join(md, fn), '-o', o]): return None
        objs.append(o)
    if not run(['arm-none-eabi-ld', '--use-blx', '--no-check-sections', '-T', os.path.join(md, name + '.ld')] + objs + ['-o', e]): return None
    if not run(['arm-none-eabi-objcopy', '-O', 'binary', e, b]): return None
    return b

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('asm'); ap.add_argument('build')
    ap.add_argument('--fix'); ap.add_argument('--only')
    a = ap.parse_args()
    os.makedirs(a.build, exist_ok=True)
    mods = disasm.load_modules(a.src)
    bad = []
    ok = 0
    for m in mods:
        if a.only and m.name != a.only: continue
        b = build_module(a.asm, a.build, m.name, m.cpu)
        if b is None: bad.append(m.name); continue
        got = open(b, 'rb').read()
        ref = b''.join(s.data for s in m.sections)
        if got == ref:
            ok += 1; print('%-6s OK' % m.name); continue
        # map file offset -> vma
        diffs = []
        n = min(len(got), len(ref))
        off = 0
        for s in m.sections:
            for i in range(len(s.data)):
                if off + i < n and got[off + i] != ref[off + i]:
                    diffs.append(s.vma + i)
            off += len(s.data)
        print('%-6s MISMATCH len got %x ref %x, %d differing bytes, first %s' % (
            m.name, len(got), len(ref), len(diffs), ' '.join('%08X' % d for d in diffs[:8])))
        bad.append(m.name)
        if a.fix and diffs:
            with open(a.fix, 'a') as f:
                # only the first diff region is trustworthy if the length changed
                cut = diffs if len(got) == len(ref) else diffs[:1]
                for d in sorted({d & ~1 for d in cut}):
                    f.write('%s %08X\n' % (m.name, d))
    print('%d/%d modules match' % (ok, ok + len(bad)))
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
