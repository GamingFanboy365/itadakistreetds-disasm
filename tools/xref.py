#!/usr/bin/env python3
"""Cross-reference report for one module, to help naming functions.

usage: xref.py <extract_dir> <module> [--top N] [--func ADDR]

  --top N      list the N most-called functions with size, callee count,
               referenced strings and I/O registers
  --func ADDR  show callers / callees / strings of one function
"""
import argparse, collections, os, re, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
import disasm

def strings_at(m, addr, maxlen=60):
    s = m.sec_at(addr)
    if not s: return None
    b = s.data[addr - s.vma:addr - s.vma + maxlen]
    end = b.find(b'\0')
    if end < 3: return None
    t = b[:end]
    if all(32 <= c < 127 for c in t): return t.decode()
    try:
        u = t.decode('shift_jis')
        return u if all(ch.isprintable() for ch in u) else None
    except UnicodeDecodeError:
        return None

def analyse(src, modname):
    mods = disasm.load_modules(src)
    m = [x for x in mods if x.name == modname][0]
    user = disasm.load_symbols(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'config', 'symbols.txt'))
    an = disasm.Analyzer(m); an.run()
    starts = sorted(an.funcs)
    import bisect
    def owner(a):
        i = bisect.bisect_right(starts, a) - 1
        return starts[i] if i >= 0 else None
    calls = collections.defaultdict(set); callers = collections.defaultdict(set)
    strs = collections.defaultdict(set); io = collections.defaultdict(set); size = collections.Counter()
    for a, ins in an.insns.items():
        f = owner(a)
        if f is None: continue
        size[f] += ins.size
        if ins.kind in ('bl', 'blx') and ins.target is not None:
            calls[f].add(ins.target); callers[ins.target].add(f)
        if ins.pool is not None and m.contains(ins.pool) and ins.pool + 4 <= m.sec_at(ins.pool).end:
            v = m.word(ins.pool)
            if 0x04000000 <= v < 0x04800000: io[f].add(v)
            st = strings_at(m, v) if m.contains(v) else None
            if st: strs[f].add(st)
    name = lambda a: user.get((modname, a)) or '%sfunc_%08X' % (m.sym_prefix, a)
    return m, an, calls, callers, strs, io, size, name

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('module')
    ap.add_argument('--top', type=int); ap.add_argument('--func')
    a = ap.parse_args()
    m, an, calls, callers, strs, io, size, name = analyse(a.src, a.module)
    if a.top:
        ranked = sorted(an.funcs, key=lambda f: -len(callers[f]))[:a.top]
        for f in ranked:
            print('%-34s %4d callers  %5d bytes  %3d callees  %s %s' % (
                name(f), len(callers[f]), size[f], len(calls[f]),
                ' '.join('%08X' % r for r in sorted(io[f]))[:60],
                ' | '.join(sorted(strs[f]))[:80]))
    if a.func:
        f = int(a.func, 16)
        print('function', name(f), 'size', size[f])
        print('callers:', ' '.join(name(c) for c in sorted(callers[f])))
        print('callees:', ' '.join(name(c) if c in an.funcs else '%08X' % c for c in sorted(calls[f])))
        print('io:', ' '.join('%08X' % r for r in sorted(io[f])))
        print('strings:', ' | '.join(sorted(strs[f])))

if __name__ == '__main__':
    main()
