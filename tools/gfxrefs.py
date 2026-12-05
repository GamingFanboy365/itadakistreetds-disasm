#!/usr/bin/env python3
"""List every call that passes a graphics file path, with its other
arguments, grouped by the calling function.

usage: tools/gfxrefs.py [module ...]        (default: every module)
       tools/gfxrefs.py --ext [module ...]  ext palette uploads only
       tools/gfxrefs.py --dyn [module ...]  sprite tiles loaded through built paths

Output (tab separated): module  caller  callee  path-arg=path  other args...
An argument is a constant (0x...), a VRAM pointer returned by one of the
SDK BG getters (e.g. G2S_GetBG0CharPtr: sub engine), or '-' when it is
computed at run time. tools/assets.py imports refs() to pair tiles,
palettes and maps the way the game does.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import msgrefs  # noqa: E402  (asm parser and constant tracer)

ROOT = msgrefs.ROOT
EXT = re.compile(r'\.(icl|icg|isc|knce|knch|ca|arc|bin|nsb\w+)$')
GETTER = re.compile(r'(?:bl|blx)\s+(G2S?)_Get(BG\d)(Char|Scr)Ptr$')

def images_for(mod):
    imgs = [(0x02000000, msgrefs.ARM9)]
    if mod.startswith('ov'):
        lay = json.load(open(os.path.join(msgrefs.EXTRACT, 'layout.json')))
        n = int(mod[2:])
        for o in lay['overlays']:
            if o['id'] == n:
                data = open(os.path.join(msgrefs.EXTRACT, 'overlay', 'overlay_%04d.bin' % n), 'rb').read()
                imgs.append((o['ram'], data))
    return imgs

def cstring(images, addr):
    for base, data in images:
        if base <= addr < base + len(data):
            o = addr - base
            e = data.find(b'\0', o)
            if 0 < e - o < 128:
                try:
                    s = data[o:e].decode('ascii')
                except UnicodeDecodeError:
                    return None
                return s if EXT.search(s) else None
    return None

def getter_arg(body, i, reg):
    """reg at body[i] holds the result of a G2(S)_Get*Ptr call?"""
    j = i - 1
    while j >= 0 and body[j] != 'LABEL':
        p = body[j]
        if msgrefs.writes(p, reg) or re.match(r'(bl|blx)\b', p):
            m = re.match(r'mov\s+%s, r0$' % reg, p)
            src = j - 1 if m else (j if reg == 'r0' else None)
            if src is not None and src >= 0:
                g = GETTER.match(body[src])
                if g:
                    return ('vram', 'main' if g.group(1) == 'G2' else 'sub', g.group(2), g.group(3).lower())
            return None
        j -= 1
    return None

def resolve(body, i, k, words, fr):
    a = msgrefs.argval(body, i, k, words, fr)
    if a and a[0] == 'const':
        return a
    if k < 4:
        return getter_arg(body, i, 'r%d' % k)
    return None

def refs(mods=None):
    """[(module, caller, index, callee, path_arg, path, [arg0..arg3])]"""
    allm = sorted(m for m in os.listdir(os.path.join(ROOT, 'asm')) if os.path.isdir(os.path.join(ROOT, 'asm', m)))
    out = []
    for m in mods or allm:
        words, funcs = msgrefs.parse_asm(m)
        images = images_for(m)
        for name, body in funcs:
            fr = msgrefs.frame(body)
            for i, ins in enumerate(body):
                c = re.match(r'(?:bl|blx)\s+(\w+)$', ins)
                if not c:
                    continue
                args = [resolve(body, i, k, words, fr) for k in range(5)]
                for k, a in enumerate(args[:4]):
                    if a and a[0] == 'const':
                        s = cstring(images, a[1])
                        if s:
                            out.append((m, name, i, c.group(1), k, s, args))
                            break
    return out

# ext palette uploaders (src, byte offset into the engine's ext palette, size).
# They copy to the ext-palette VRAM bank after the matching GX_ResetBankFor*,
# and the GX_SetBankFor* that follows also turns the DISPCNT ext-palette bit on.
EXT_UPLOAD = {'func_02005BCC': 'ext_bg_main', 'func_02005CCC': 'ext_obj_main',
              'func_02005D94': 'ext_obj_sub'}
HEAP_LOAD = 'func_020325BC'   # path -> heap buffer

def ext_loads(mods=None, found=None):
    """[(module, caller, region, path, offset, size)] for every ext palette
    upload whose source is the heap copy of a constant-path file, loaded in
    the same straight-line run: buf = func_020325BC(path); ...; upload(buf, off, size)."""
    allm = sorted(m for m in os.listdir(os.path.join(ROOT, 'asm')) if os.path.isdir(os.path.join(ROOT, 'asm', m)))
    found = found if found is not None else refs(mods)
    at = {(r[0], r[1], r[2]): r[5] for r in found if r[3] == HEAP_LOAD and r[4] == 0}
    out = []
    for m in mods or allm:
        words, funcs = msgrefs.parse_asm(m)
        for name, body in funcs:
            fr = msgrefs.frame(body)
            for i, ins in enumerate(body):
                c = re.match(r'(?:bl|blx)\s+(\w+)$', ins)
                if not c or c.group(1) not in EXT_UPLOAD:
                    continue
                off = msgrefs.argval(body, i, 1, words, fr)
                size = msgrefs.argval(body, i, 2, words, fr)
                if not (off and off[0] == 'const' and size and size[0] == 'const'):
                    continue
                # r0 <- rX <- result of the heap load, no other write to rX between
                j, reg, path = i - 1, 'r0', None
                while j >= 0 and body[j] != 'LABEL':
                    p = body[j]
                    if reg == 'r0':
                        mm = re.match(r'mov\s+r0, (r\d+|sb|sl|fp)$', p)
                        if mm:
                            reg = mm.group(1)
                        elif msgrefs.writes(p, 'r0') and not re.match(r'(bl|blx)\b', p):
                            break
                    else:
                        if re.match(r'mov\s+%s, r0$' % reg, p) and j > 0:
                            path = at.get((m, name, j - 1))
                            break
                        if msgrefs.writes(p, reg):
                            break
                    j -= 1
                if path:
                    out.append((m, name, EXT_UPLOAD[c.group(1)], path, off[1], size[1]))
    return out

_parsed = {}

def parsed(m):
    if m not in _parsed:
        _parsed[m] = msgrefs.parse_asm(m)
    return _parsed[m]

def all_modules():
    return sorted(m for m in os.listdir(os.path.join(ROOT, 'asm')) if os.path.isdir(os.path.join(ROOT, 'asm', m)))

def raw_args(mod, fn, idx, n=5):
    """msgrefs argument values (('const', v) / ('arg', k) / None) at the
    call at body index idx of fn."""
    words, funcs = parsed(mod)
    for name, body in funcs:
        if name == fn:
            fr = msgrefs.frame(body)
            return [msgrefs.argval(body, idx, k, words, fr) for k in range(n)]
    return [None] * n

def args_at_callers(fn, k, callmap, depth=2):
    """[(module, caller, ('const', v) | None)] for argument k of fn at every
    direct call site, following pass-through arguments up to depth levels."""
    out = []
    for m, c in callmap.get(fn, ()):
        words, funcs = parsed(m)
        for name, body in funcs:
            if name != c:
                continue
            fr = msgrefs.frame(body)
            for i, ins in enumerate(body):
                if re.match(r'(?:bl|blx)\s+%s$' % re.escape(fn), ins):
                    a = msgrefs.argval(body, i, k, words, fr)
                    if a and a[0] == 'arg' and depth > 0:
                        out += args_at_callers(c, a[1], callmap, depth - 1)
                    else:
                        out.append((m, c, a if a and a[0] == 'const' else None))
    return out

def callers(mods=None):
    """callee name -> sorted [(module, caller)] for every direct bl/blx."""
    allm = sorted(m for m in os.listdir(os.path.join(ROOT, 'asm')) if os.path.isdir(os.path.join(ROOT, 'asm', m)))
    res = {}
    for m in mods or allm:
        _, funcs = msgrefs.parse_asm(m)
        for name, body in funcs:
            for ins in body:
                c = re.match(r'(?:bl|blx)\s+(\w+)$', ins)
                if c:
                    res.setdefault(c.group(1), set()).add((m, name))
    return {k: sorted(v) for k, v in res.items()}

# ---- sprites whose path is built at run time -------------------------------

KNCH_LOAD = 'func_02030534'   # (knch path, engine 1=main/2=sub, vram offset, ctx)

def any_cstring(images, addr):
    for base, data in images:
        if base <= addr < base + len(data):
            o = addr - base
            e = data.find(b'\0', o)
            if 0 < e - o < 160:
                try:
                    return data[o:e].decode('ascii')
                except UnicodeDecodeError:
                    return None
    return None

def word_at(images, addr):
    for base, data in images:
        if base <= addr and addr + 4 <= base + len(data):
            return int.from_bytes(data[addr - base:addr - base + 4], 'little')
    return None

def all_files():
    root = os.path.join(msgrefs.EXTRACT, 'files')
    out = []
    for dp, _, fns in os.walk(root):
        for f in fns:
            out.append('/' + os.path.relpath(os.path.join(dp, f), root).replace(os.sep, '/'))
    return sorted(out)

def fmt_regex(s):
    """printf format -> regex over file paths (case-insensitive, as FS is)."""
    out, i = '', 0
    while i < len(s):
        m = re.match(r'%(0?)(\d*)([dsc])', s[i:])
        if m:
            w = int(m.group(2)) if m.group(2) else None
            out += {'d': r'\d{%d}' % w if w and m.group(1) else r'\d+',
                    's': r'.*', 'c': r'.'}[m.group(3)]
            i += len(m.group(0))
        else:
            out += re.escape(s[i]); i += 1
    return re.compile(out + '$', re.I)

def path_candidates(s, files, ext):
    """Files of type ext that string s (referenced by the loading function)
    can name: the path itself, a path prefix, or a printf format."""
    if '%' in s:
        rx = fmt_regex(s)
        return [f for f in files if f.lower().endswith(ext) and rx.match(f)], 'format "%s"' % s
    if not s.startswith('/'):
        return [], None
    low = s.lower()
    if low.endswith(ext):
        return [f for f in files if f.lower() == low], 'path'
    if len(s.rsplit('/', 1)[-1]) >= 3:     # a file-name prefix, not just a folder
        return [f for f in files if f.lower().startswith(low) and f.lower().endswith(ext)], 'prefix "%s"' % s
    return [], None

def dyn_obj_loads(mods=None):
    """[(module, fn, engine, knch path, how)] for functions that load a .knch
    whose path is built at run time, to one constant engine, and reference
    strings (directly or through a table of string pointers) that name it."""
    allm = sorted(m for m in os.listdir(os.path.join(ROOT, 'asm')) if os.path.isdir(os.path.join(ROOT, 'asm', m)))
    files = all_files()
    out = []
    for m in mods or allm:
        words, funcs = msgrefs.parse_asm(m)
        images = images_for(m)
        for name, body in funcs:
            fr = msgrefs.frame(body)
            engines = set()
            for i, ins in enumerate(body):
                if re.match(r'(?:bl|blx)\s+%s$' % KNCH_LOAD, ins):
                    p = msgrefs.argval(body, i, 0, words, fr)
                    e = msgrefs.argval(body, i, 1, words, fr)
                    if p and p[0] == 'const' and any_cstring(images, p[1]):
                        continue            # constant path: refs() has it
                    engines.add(e[1] if e and e[0] == 'const' else None)
            if len(engines) != 1 or None in engines:
                continue                    # none, or engine unknown/mixed
            eng = engines.pop()
            strs = []
            for ins in body:
                mm = re.match(r'ldr\s+\w+, (\w*data_[0-9A-F]+)$', ins)
                if not mm or mm.group(1) not in words:
                    continue
                a = words[mm.group(1)]
                st = any_cstring(images, a)
                if st:
                    strs.append(st)
                    continue
                k = 0                       # a table of string pointers?
                while k < 256:
                    w = word_at(images, a + 4 * k)
                    st = any_cstring(images, w) if w else None
                    if not st or not st.startswith('/'):
                        break
                    strs.append(st); k += 1
            seen = set()
            for st in strs:
                cands, how = path_candidates(st, files, '.knch')
                for c in cands:
                    if c not in seen:
                        seen.add(c)
                        out.append((m, name, eng, c, how))
    return out

def fmt(a):
    if a is None:
        return '-'
    if a[0] == 'const':
        return '%#x' % a[1]
    return '%s:%s%s' % (a[1], a[2], a[3])

def main():
    if sys.argv[1:2] == ['--dyn']:
        for r in dyn_obj_loads(sys.argv[2:] or None):
            print('%s\t%s\tengine=%d\t%s\t%s' % r)
        return
    if sys.argv[1:2] == ['--ext']:
        for r in ext_loads(sys.argv[2:] or None):
            print('%s\t%s\t%s\t%s\toff=%#x size=%#x' % r)
        return
    for m, caller, _, callee, k, path, args in refs(sys.argv[1:] or None):
        rest = [fmt(a) for j, a in enumerate(args) if j != k]
        print('\t'.join([m, caller, callee, 'r%d=%s' % (k, path)] + rest))

if __name__ == '__main__':
    main()
