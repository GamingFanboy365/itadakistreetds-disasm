#!/usr/bin/env python3
"""List every call that passes a graphics file path, with its other
arguments, grouped by the calling function.

usage: tools/gfxrefs.py [module ...]        (default: every module)
       tools/gfxrefs.py --ext [module ...]  ext palette uploads only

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

def fmt(a):
    if a is None:
        return '-'
    if a[0] == 'const':
        return '%#x' % a[1]
    return '%s:%s%s' % (a[1], a[2], a[3])

def main():
    if sys.argv[1:2] == ['--ext']:
        for r in ext_loads(sys.argv[2:] or None):
            print('%s\t%s\t%s\t%s\toff=%#x size=%#x' % r)
        return
    for m, caller, _, callee, k, path, args in refs(sys.argv[1:] or None):
        rest = [fmt(a) for j, a in enumerate(args) if j != k]
        print('\t'.join([m, caller, callee, 'r%d=%s' % (k, path)] + rest))

if __name__ == '__main__':
    main()
