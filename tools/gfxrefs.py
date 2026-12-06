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
import glob, json, os, re, sys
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

# Char-base getters not named in the symbols, identified by the register
# they read (BGxCNT char base bits, like the named SDK getters):
#   func_020044C8 main BG2CNT, func_02004558 main BG3CNT,
#   func_02004518 sub BG2CNT, func_020045B0 sub BG3CNT
CHAR_GETTERS = {'func_020044C8': ('main', 'BG2'), 'func_02004558': ('main', 'BG3'),
                'func_02004518': ('sub', 'BG2'), 'func_020045B0': ('sub', 'BG3')}
# func_02031714(i): char base of BG i (0-3 main BG0-3, 4-7 sub BG0-3)
CHAR_BY_INDEX = 'func_02031714'

def _getter_at(body, j):
    """('vram', engine, 'BGn', 'char'|'scr') if body[j] calls a getter."""
    g = GETTER.match(body[j])
    if g:
        return ('vram', 'main' if g.group(1) == 'G2' else 'sub', g.group(2), g.group(3).lower())
    c = re.match(r'(?:bl|blx)\s+(\w+)$', body[j])
    if c and c.group(1) in CHAR_GETTERS:
        return ('vram',) + CHAR_GETTERS[c.group(1)] + ('char',)
    if c and c.group(1) == CHAR_BY_INDEX:
        k = j - 1                            # r0 = constant index just before
        while k >= 0 and body[k] != 'LABEL':
            if msgrefs.writes(body[k], 'r0') or re.match(r'(bl|blx)\b', body[k]):
                mm = re.match(r'mov\s+r0, #(\d+|0x[0-9a-f]+)$', body[k])
                if mm and int(mm.group(1), 0) < 8:
                    n = int(mm.group(1), 0)
                    return ('vram', 'main' if n < 4 else 'sub', 'BG%d' % (n % 4), 'char')
                return None
            k -= 1
    return None

def getter_arg(body, i, reg, off=0):
    """reg at body[i] holds the result of a char/screen base getter (plus
    a constant offset, returned as a 5th element when it is not 0)?"""
    j = i - 1
    while j >= 0 and body[j] != 'LABEL':
        p = body[j]
        if msgrefs.writes(p, reg) or re.match(r'(bl|blx)\b', p):
            m = re.match(r'mov\s+%s, r0$' % reg, p)
            a = re.match(r'add\s+%s, (\w+), #(0x[0-9a-f]+|\d+)$' % reg, p)
            if a and off == 0:
                return getter_arg(body, j, a.group(1), int(a.group(2), 0))
            src = j - 1 if m else (j if reg == 'r0' else None)
            if src is not None and src >= 0:
                g = _getter_at(body, src)
                if g:
                    return g + ((off,) if off else ())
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

# Functions that sprintf a graphics path into a caller's buffer:
# name -> (module, buffer arg, function(images, args) -> path or None).
def _shop_path(images, a):
    """ov01_func_021CA368(obj, buf, kind, num, ext): sprintf(buf,
    "%s/shop_%s_%02d%s", "/Other_scene/shop", kinds[kind], num, exts[ext])
    with the format at 0x0223C3F4, the folder at 0x0223C408 and the string
    tables kinds at 0x0223C3B0 and exts at 0x0223C3B8."""
    if not all(x and x[0] == 'const' for x in (a[2], a[3], a[4])):
        return None
    fmt_, folder = any_cstring(images, 0x0223C3F4), any_cstring(images, 0x0223C408)
    kind = any_cstring(images, word_at(images, 0x0223C3B0 + 4 * a[2][1]) or 0)
    ext = any_cstring(images, word_at(images, 0x0223C3B8 + 4 * a[4][1]) or 0)
    if fmt_ != '%s/shop_%s_%02d%s' or not (folder and kind and ext):
        return None
    return fmt_ % (folder, kind, a[3][1], ext)

PATH_BUILDERS = {'ov01_func_021CA368': ('ov01', 1, _shop_path)}

# Thin wrappers, reported as the call they make:
# name -> (module, callee, path arg, function(args) -> callee's args or None)
def _const(a):
    return a[1] if a and a[0] == 'const' else None

WRAPPERS = {
    # bx to func_02030494 (load a .knce)
    'ov01_func_021D112C': ('ov01', 'func_02030494', 0, lambda a: [None, None, None, None, None]),
    # func_02030534(path, engine, func_02030E24(engine), 0)
    'ov01_func_021D1138': ('ov01', 'func_02030534', 1, lambda a: [None, a[0], None, ('const', 0), None]),
    # buf = func_020325BC(path); copy 0x200 bytes to OBJ palette RAM, main
    # (func_020053E0) if engine == 1, else sub (func_02005438)
    'ov01_func_021D10D4': ('ov01', 'func_020326B4', 1, lambda a: None if _const(a[0]) is None else
                           [None, ('const', 0x05000200 if _const(a[0]) == 1 else 0x05000600), None, None, None]),
}

def _stack_buf(body, i, reg):
    """N if reg at body[i] was last set by 'add reg, sp, #N' (same block)."""
    j = i - 1
    while j >= 0 and body[j] != 'LABEL':
        if msgrefs.writes(body[j], reg) or re.match(r'(bl|blx)\b', body[j]):
            mm = re.match(r'add\s+%s, sp, #(0x[0-9a-f]+|\d+)$' % reg, body[j])
            return int(mm.group(1), 0) if mm else None
        j -= 1
    return None

def refs(mods=None):
    out = []
    for r in _refs(mods):
        w = WRAPPERS.get(r[3])
        if w and w[0] == r[0] and r[4] == w[2]:
            a = w[3](r[6])
            if a is None:
                continue
            a[0] = ('const', 0)            # the path argument (shown as path=)
            r = (r[0], r[1], r[2], w[1], 0, r[5], a)
        out.append(r)
    return out

def _refs(mods=None):
    """[(module, caller, index, callee, path_arg, path, [arg0..arg3])]
    A path built by a PATH_BUILDERS call into a stack buffer counts as
    constant for the calls after it in the same straight-line block."""
    allm = sorted(m for m in os.listdir(os.path.join(ROOT, 'asm')) if os.path.isdir(os.path.join(ROOT, 'asm', m)))
    out = []
    for m in mods or allm:
        words, funcs = msgrefs.parse_asm(m)
        images = images_for(m)
        for name, body in funcs:
            fr = msgrefs.frame(body)
            built = {}                       # stack offset -> path
            for i, ins in enumerate(body):
                if ins == 'LABEL':
                    built = {}
                    continue
                c = re.match(r'(?:bl|blx)\s+(\w+)$', ins)
                if not c:
                    continue
                args = [resolve(body, i, k, words, fr) for k in range(5)]
                pb = PATH_BUILDERS.get(c.group(1))
                if pb and pb[0] == m:
                    raw = [msgrefs.argval(body, i, k, words, fr) for k in range(5)]
                    off = _stack_buf(body, i, 'r%d' % pb[1])
                    if off is not None:
                        built[off] = pb[2](images, raw)
                    continue
                hit = False
                for k, a in enumerate(args[:4]):
                    if a and a[0] == 'const':
                        s = cstring(images, a[1])
                        if s:
                            out.append((m, name, i, c.group(1), k, s, args))
                            hit = True
                            break
                if not hit and built:
                    for k in range(4):
                        off = _stack_buf(body, i, 'r%d' % k)
                        if off is not None and built.get(off):
                            out.append((m, name, i, c.group(1), k, built[off], args))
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
    # wrappers whose path is built with sprintf: each call site with constant
    # arguments counts as an upload in the caller
    cm = None
    for fn, (fm, path, eng_k, slot_k) in EXT_WRAPPERS.items():
        if mods and fm not in mods:
            continue
        cm = cm or callers()
        engs = {(x[0], x[1]): x[2] for x in args_at_callers(fn, eng_k, cm, depth=0)}
        for (m, c), slot in {(x[0], x[1]): x[2] for x in args_at_callers(fn, slot_k, cm, depth=0)}.items():
            eng = engs.get((m, c))
            if eng and slot and eng[1] in (1, 2):
                out.append((m, c, 'ext_obj_main' if eng[1] == 1 else 'ext_obj_sub', path, slot[1] << 9, 0x200))
    return out

# ov01_func_021D0134(engine, slot, count): sprintf("%s/%s", "/Other_scene/shop",
# "Ava.icl"), heap-load it, upload 0x200 bytes at slot << 9 as the main
# (engine 1, func_02005CCC) or sub (engine 2, func_02005D94) OBJ extended
# palette, then reserve VRAM for `count` shop avatars on that engine.
EXT_WRAPPERS = {'ov01_func_021D0134': ('ov01', '/Other_scene/shop/Ava.icl', 0, 1)}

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

# palette copiers (src, byte offset, size) -> palette RAM region + offset;
# a CPU copy for small sizes, DMA otherwise (asm/arm9/main_02000000.s)
PLTT_COPY = {'func_02005334': 0x05000000, 'func_020053E0': 0x05000200,
             'func_02005388': 0x05000400, 'func_02005438': 0x05000600}

def _base_reg_const(body, i, reg, words, fr):
    a = msgrefs.trace(body, i, reg, words, fr)
    return a[1] if a and a[0] == 'const' else None

# --- object fields -------------------------------------------------------
# Many scenes keep their heap copies in fields of an object (`str r0,
# [obj, #0x2e4]`) whose address is a global passed as the first argument
# (`ldr r0, =0x02229D04; bl ...`). A field then has a fixed address when
# every call site of the function passes a known constant, directly or as
# its own first argument. Functions whose address appears as a data word
# (function-pointer tables, tasks) can be called from anywhere, so they
# count as unresolved.

_SAVED = ('r4', 'r5', 'r6', 'r7', 'r8', 'sb', 'sl', 'fp')
_addr_cache = {}

def _fn_addresses():
    """(name -> {(module, address)}, module -> set of .word values,
    module -> (lowest, highest) label address)."""
    if not _addr_cache:
        names, words, span = {}, {}, {}
        for f in glob.glob(os.path.join(ROOT, 'asm', '*', '*.s')):
            mod = os.path.basename(os.path.dirname(f))
            ws = words.setdefault(mod, set())
            for line in open(f):
                m = re.match(r'(\w+): @ 0x([0-9A-F]+)', line)
                if m:
                    a = int(m.group(2), 16)
                    lo, hi = span.get(mod, (a, a))
                    span[mod] = (min(lo, a), max(hi, a))
                    if 'data_' not in m.group(1):
                        names.setdefault(m.group(1), set()).add((mod, a))
                    continue
                w = re.match(r'\s*\.word (?:0x([0-9A-F]+)|(\w+))', line)
                if w and w.group(1):
                    ws.add(int(w.group(1), 16))
                elif w:
                    ws.add(w.group(2))          # a pointer written as a symbol
        _addr_cache.update(n=names, w=words, s=span)
    return _addr_cache['n'], _addr_cache['w'], _addr_cache['s']

_ptr_cache = {}

def pointer_users(fn):
    """Functions that load (ldr rX, label) the address of a data block
    holding a word that names fn, in modules that can be loaded with fn's.
    None when some such block is not loaded by any function (its use is
    unknown). A function that takes the block's address may call fn or
    pass it on (e.g. register it as a scene callback)."""
    if not _ptr_cache:
        blocks, loads = {}, {}
        for f in glob.glob(os.path.join(ROOT, 'asm', '*', '*.s')):
            mod = os.path.basename(os.path.dirname(f))
            label, cur = None, None
            for line in open(f):
                m = re.match(r'(\w+): @ 0x([0-9A-F]+)', line)
                if m:
                    if 'data_' in m.group(1):
                        label = m.group(1)
                    else:
                        label, cur = None, m.group(1)
                    continue
                w = re.match(r'\s*\.word (?:0x([0-9A-F]+)|(\w+))', line)
                if w:
                    v = int(w.group(1), 16) if w.group(1) else w.group(2)
                    blocks.setdefault(v, set()).add((mod, label))
                    continue
                l = re.match(r'\s+ldr\w*\s+\w+, (\w*data_[0-9A-F]+)$', line)
                if l and cur:
                    loads.setdefault((mod, l.group(1)), set()).add((mod, cur))
        _ptr_cache.update(b=blocks, l=loads)
    names, words, span = _fn_addresses()
    out = set()
    for mod, a in names.get(fn, ()):
        lo, hi = span[mod]
        for key in (fn, a, a | 1):
            for omod, label in _ptr_cache['b'].get(key, ()):
                olo, ohi = span.get(omod, (None, None))
                if omod != mod and olo is not None and olo <= hi and lo <= ohi:
                    continue
                users = _ptr_cache['l'].get((omod, label)) if label else None
                if not users:
                    return None
                out |= users
    return out

def address_taken(fn):
    """Does a data word anywhere that can be loaded with fn's module hold
    fn's address? Modules whose address ranges overlap fn's (other
    overlays in the same slot) are never loaded with it."""
    names, words, span = _fn_addresses()
    for mod, a in names.get(fn, ()):
        lo, hi = span[mod]
        for other, ws in words.items():
            olo, ohi = span.get(other, (None, None))
            if other != mod and olo is not None and olo <= hi and lo <= ohi:
                continue
            if a in ws or (a | 1) in ws or fn in ws:
                return True
    return False

def this_regs(body):
    """Callee-saved registers that hold the incoming r0 everywhere after
    their single `mov reg, r0`, made in the entry block while r0 is still
    the argument."""
    out = set()
    for reg in _SAVED:
        defs = [k for k, q in enumerate(body) if _writes_any(q, reg)]
        if len(defs) != 1 or body[defs[0]] != 'mov %s, r0' % reg:
            continue
        k = defs[0]
        if any(q == 'LABEL' or re.match(r'(b|bl|blx|bx)\b', q) or msgrefs.writes(q, 'r0') for q in body[:k]):
            continue
        out.add(reg)
    return out

def _writes_any(q, reg):
    """Like msgrefs.writes, plus base write-back; pop/ldm (returns) ignored."""
    if q.startswith(('pop', 'ldm')) and not re.match(r'ldm\w*\s+%s!' % reg, q):
        return False
    if re.search(r'\[%s(?:, [^\]]*)?\]!|\[%s\], ' % (reg, reg), q):
        return True
    return msgrefs.writes(q, reg)

def _single_const(body, i, reg, words):
    """Constant a callee-saved reg holds at body[i] when its only write in
    the function is an earlier `ldr reg, =const` or `mov reg, #const`."""
    if reg not in _SAVED:
        return None
    defs = [k for k, q in enumerate(body) if _writes_any(q, reg)]
    if len(defs) != 1 or defs[0] >= i:
        return None
    q = body[defs[0]]
    m = re.match(r'ldr\s+%s, (\w*data_[0-9A-F]+)$' % reg, q)
    if m and m.group(1) in words:
        return words[m.group(1)]
    m = re.match(r'mov\s+%s, #(0x[0-9a-f]+|\d+)$' % reg, q)
    return int(m.group(1), 0) if m else None

def obj_val(body, i, reg, words, fr, tregs, depth=0):
    """reg at body[i]: ('const', v), ('this', off) or None."""
    a = msgrefs.trace(body, i, reg, words, fr)
    if a and a[0] == 'const':
        return a
    if a == ('arg', 0):
        return ('this', 0)
    if depth > 6:
        return None
    j = i - 1
    while j >= 0:
        q = body[j]
        if q == 'LABEL' or re.match(r'(b|bx)\b', q) or (re.match(r'(bl|blx)\b', q) and reg in ('r0', 'r1', 'r2', 'r3', 'ip', 'lr')):
            break
        if _writes_any(q, reg):
            m = re.match(r'mov\s+%s, (\w+)$' % reg, q)
            if m:
                return obj_val(body, j, m.group(1), words, fr, tregs, depth + 1)
            m = re.match(r'add\s+%s, (\w+), #(0x[0-9a-f]+|\d+)$' % reg, q)
            if m:
                v = obj_val(body, j, m.group(1), words, fr, tregs, depth + 1)
                return (v[0], v[1] + int(m.group(2), 0)) if v else None
            return None
        j -= 1
    if reg in tregs:
        return ('this', 0)
    c = _single_const(body, i, reg, words)
    return ('const', c) if c is not None else None

_raw_cache = {}

def _raw_body(mod, fn):
    """fn's lines with label names kept (msgrefs.parse_asm drops them)."""
    if mod not in _raw_cache:
        d, cur = {}, None
        for f in sorted(glob.glob(os.path.join(ROOT, 'asm', mod, '*.s'))):
            for line in open(f):
                # the same lines, in the same order, as msgrefs.parse_asm
                # keeps (so indices match); code after a mid-function
                # literal pool stays in the function
                m = re.match(r'(\w+): @ 0x[0-9A-F]+', line)
                if m and 'data_' not in m.group(1):
                    cur = d.setdefault(m.group(1), [])
                elif m:
                    pass
                elif cur is not None and line.startswith('.L'):
                    cur.append(line.split(':')[0])
                elif cur is not None and line.startswith('\t') and not line.startswith('\t.'):
                    cur.append(line.strip())
        _raw_cache[mod] = d
    return _raw_cache[mod].get(fn)

def never_returns(mod, fn):
    """True when control that enters fn can never leave it: no pop/ldm of
    pc, no bx, no other write to pc except an `add pc, pc, rX` jump table,
    every branch goes to one of fn's own labels, and the last instruction
    is an unconditional branch (it does not run on into the next
    function). It loops until the system is reset or powered off."""
    body = _raw_body(mod, fn)
    if not body:
        return False
    own = {q for q in body if q.startswith('.L')}
    code = [q for q in body if not q.startswith('.L') and not q.endswith(('func_start', 'func_end')) and
            not re.match(r'\w+_func_start\b', q)]
    for q in code:
        if re.match(r'(pop|ldm)\w*\s.*\bpc\b', q) or re.match(r'bx\w*\s', q):
            return False
        if re.match(r'(mov|sub|ldr)\w*\s+pc\b', q) or \
           (re.match(r'add\w*\s+pc\b', q) and not re.match(r'add\w*\s+pc, pc, \w+', q)):
            return False
        m = re.match(r'b(?:eq|ne|cs|cc|hs|lo|mi|pl|vs|vc|hi|ls|ge|lt|gt|le|al)?\s+(\S+)$', q)
        if m and m.group(1) not in own:
            return False
    return bool(code) and re.match(r'b\s+\.L\w+$', code[-1]) is not None

def callee_closure(fn, limit=20000):
    """Every function fn can call directly or indirectly through bl/blx
    (names; pointer calls not followed)."""
    if not hasattr(callee_closure, 'fwd'):
        fwd = {}
        for callee, cs in callmap().items():
            for m, c in cs:
                fwd.setdefault(c, set()).add(callee)
        callee_closure.fwd = fwd
    seen, todo = set(), [fn]
    while todo and len(seen) < limit:
        f = todo.pop()
        if f in seen:
            continue
        seen.add(f)
        todo += callee_closure.fwd.get(f, ())
    return seen

_this_cache = {}

def this_consts(fn, callmap, depth=4):
    """Set of constant first arguments fn is called with, or None if any
    call site is unresolved (or fn is called through a pointer)."""
    if fn in _this_cache:
        return _this_cache[fn]
    _this_cache[fn] = None               # recursion guard
    sites = callmap.get(fn, ())
    if not sites or address_taken(fn) or depth == 0:
        return None
    out = set()
    for m, c in sites:
        words, funcs = parsed(m)
        for name, body in funcs:
            if name != c:
                continue
            fr, tregs = msgrefs.frame(body), this_regs(body)
            for i, ins in enumerate(body):
                if not re.match(r'(?:bl|blx)\s+%s$' % re.escape(fn), ins):
                    continue
                v = obj_val(body, i, 'r0', words, fr, tregs)
                if v and v[0] == 'const':
                    out.add(v[1])
                elif v and v[0] == 'this':
                    up = this_consts(c, callmap, depth - 1)
                    if up is None:
                        return None
                    out |= {x + v[1] for x in up}
                else:
                    return None
    _this_cache[fn] = out
    return out

_callmap = {}

def callmap():
    if not _callmap:
        _callmap.update(callers())
    return _callmap

def field_addrs(m, name, body, j, reg, words, fr, tregs, off):
    """Addresses [reg + off] can name at body[j] (constant base, or a
    field of this with every this resolved), or None."""
    v = obj_val(body, j, reg, words, fr, tregs)
    if v and v[0] == 'const':
        return {v[1] + off}
    if v and v[0] == 'this':
        t = this_consts(name, callmap())
        if t:
            return {x + v[1] + off for x in t}
    return None

def heap_fields(mods=None, found=None):
    """{address: path}: a global field that receives the heap copy of a
    constant-path file (buf = func_020325BC(path); str r0, [base, #off])."""
    found = found if found is not None else refs(mods)
    at = {(r[0], r[1], r[2]): r[5] for r in found if r[3] == HEAP_LOAD and r[4] == 0}
    out = {}
    for m in mods or all_modules():
        words, funcs = parsed(m)
        for name, body in funcs:
            fr = msgrefs.frame(body)
            for i, ins in enumerate(body):
                path = at.get((m, name, i))
                if not path:
                    continue
                for j in range(i + 1, min(i + 6, len(body))):
                    mm = re.match(r'str\s+r0, \[(\w+)(?:, #(0x[0-9a-f]+|\d+))?\]$', body[j])
                    if mm:
                        for b in field_addrs(m, name, body, j, mm.group(1), words, fr,
                                             this_regs(body), int(mm.group(2) or '0', 0)) or ():
                            out.setdefault(b, set()).add(path)
                        break
                    if body[j] == 'LABEL' or re.match(r'(bl|blx|b|bx)\b', body[j]) or msgrefs.writes(body[j], 'r0'):
                        break
    return {a: p.pop() for a, p in out.items() if len(p) == 1}   # one file per field only

def heap_palette_copies(mods=None, found=None):
    """[(module, fn, index, dest, path, size|None)] for palette copies whose
    source is a global field holding a heap-loaded file (heap_fields)."""
    fields = heap_fields(mods, found)
    out = []
    for m in mods or all_modules():
        words, funcs = parsed(m)
        for name, body in funcs:
            fr = msgrefs.frame(body)
            for i, ins in enumerate(body):
                c = re.match(r'(?:bl|blx)\s+(\w+)$', ins)
                if not c or c.group(1) not in PLTT_COPY:
                    continue
                off = msgrefs.argval(body, i, 1, words, fr)
                if not (off and off[0] == 'const'):
                    continue
                size = msgrefs.argval(body, i, 2, words, fr)
                src = None
                j = i - 1
                while j >= 0 and body[j] != 'LABEL':
                    q = body[j]
                    mm = re.match(r'ldr\s+r0, \[(\w+)(?:, #(0x[0-9a-f]+|\d+))?\]$', q)
                    mm2 = re.match(r'ldm(?:ia)?\s+(\w+), \{r0[,}]', q)
                    if mm or mm2:
                        reg = (mm or mm2).group(1)
                        b = _base_reg_const(body, j, reg, words, fr)
                        if b is not None:
                            src = fields.get(b + (int(mm.group(2) or '0', 0) if mm else 0))
                        break
                    if re.match(r'(bl|blx|b|bx)\b', q) or msgrefs.writes(q, 'r0'):
                        break
                    j -= 1
                if src:
                    out.append((m, name, i, PLTT_COPY[c.group(1)] + off[1], src,
                                size[1] if size and size[0] == 'const' else None))
    return out

def _arg_values(m, name, body, i, k, words, fr, callmap):
    """Constant values argument k can have at body[i] (through callers)."""
    a = msgrefs.argval(body, i, k, words, fr)
    if a and a[0] == 'const':
        return [a[1]]
    if a and a[0] == 'arg' and callmap is not None:
        vals = [v for _, _, v in args_at_callers(name, a[1], callmap)]
        if vals and all(v is not None for v in vals):
            return sorted({v[1] for v in vals})
    return None

def runtime_writes(mods=None, callmap=None):
    """[(module, fn, region, first entry, count, why)] for palette RAM the
    code rewrites at run time through shared routines:
      func_02051A10(win, bg, tile, slot, ...)  message window: colours 0-3
          of BG slot `slot` (func_02051CBC copies the 4-colour text scheme
          there), main engine for bg 0-3, sub for 4-7
      func_02052910(state, icl, mode, first, slot, count, main)  palette
          animation: `count` OBJ colours from slot*16+first, main OBJ if
          main != 0 else sub OBJ (func_02042E0C task)
    Calls whose arguments are not constant are skipped."""
    callmap = callmap if callmap is not None else callers(mods)
    out = []
    for m in mods or all_modules():
        words, funcs = parsed(m)
        for name, body in funcs:
            fr = msgrefs.frame(body)
            for i, ins in enumerate(body):
                c = re.match(r'(?:bl|blx)\s+(func_02051A10|func_02052910)$', ins)
                if not c:
                    continue
                if c.group(1) == 'func_02051A10':
                    bgs = _arg_values(m, name, body, i, 1, words, fr, callmap)
                    slots = _arg_values(m, name, body, i, 3, words, fr, callmap)
                    for bg in bgs or []:
                        for sl in slots or []:
                            if 0 <= bg <= 7 and 0 <= sl <= 15:
                                out.append((m, name, 'bg_main' if bg < 4 else 'bg_sub', sl * 16, 4,
                                            'message window (func_02051A10)'))
                else:
                    first = _arg_values(m, name, body, i, 3, words, fr, callmap)
                    slots = _arg_values(m, name, body, i, 4, words, fr, callmap)
                    count = _arg_values(m, name, body, i, 5, words, fr, callmap)
                    main = _arg_values(m, name, body, i, 6, words, fr, callmap)
                    for f0 in first or []:
                        for sl in slots or []:
                            for n in count or []:
                                for mn in main or []:
                                    out.append((m, name, 'obj_main' if mn else 'obj_sub', sl * 16 + f0, n,
                                                'palette animation (func_02052910)'))
    return out

KNCE_LOAD = 'func_02030494'    # knce path -> heap copy
VRAM_NEED = 'func_02030254'    # (knce, engine) -> OBJ VRAM bytes its cells need

def embedded_reserves(mods=None, found=None):
    """[(module, fn, knce path, engine arg)] where a .knce loaded from a
    constant path goes straight into func_02030254(knce, engine), which
    sizes its OBJ VRAM on that engine (r0 untouched since the load).
    engine arg is ('const', v), ('arg', k) or None."""
    found = found if found is not None else refs(mods)
    at = {(r[0], r[1], r[2]): r[5] for r in found if r[3] == KNCE_LOAD and r[4] == 0}
    out = []
    for m in mods or all_modules():
        words, funcs = parsed(m)
        for name, body in funcs:
            fr = msgrefs.frame(body)
            for i, ins in enumerate(body):
                if not re.match(r'(?:bl|blx)\s+%s$' % VRAM_NEED, ins):
                    continue
                j = i - 1
                while j >= 0 and body[j] != 'LABEL':
                    p = body[j]
                    if re.match(r'(?:bl|blx)\s+%s$' % KNCE_LOAD, p):
                        path = at.get((m, name, j))
                        if path:
                            out.append((m, name, path, msgrefs.argval(body, i, 1, words, fr)))
                        break
                    if re.match(r'(bl|blx|b|bx)\b', p) or msgrefs.writes(p, 'r0'):
                        break
                    j -= 1
    return out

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

# ---- BG control registers ---------------------------------------------------

BGCNT = {0x04000008 + 2 * n: ('main', n) for n in range(4)}
BGCNT.update({0x04001008 + 2 * n: ('sub', n) for n in range(4)})
_IMM = r'#(-?0x[0-9a-f]+|-?\d+)'

def _bits(body, j, reg, words, fr, depth=0):
    """(known mask, value) of reg just before body[j], following the
    straight-line ops that build it (mov/ldr const, and, bic, orr; an ldrh of
    the old value leaves every bit unknown). Bits outside 16 are ignored."""
    full = 0xFFFF
    if depth > 12:
        return 0, 0
    c = msgrefs.trace(body, j, reg, words, fr)
    if c and c[0] == 'const':
        return full, c[1] & full
    k = j - 1
    while k >= 0 and body[k] != 'LABEL':
        p = body[k]
        if re.match(r'(bl|blx)\b', p) and reg in ('r0', 'r1', 'r2', 'r3', 'ip'):
            return 0, 0
        if msgrefs.writes(p, reg):
            break
        k -= 1
    else:
        return 0, 0
    if k < 0 or body[k] == 'LABEL':
        return 0, 0
    p = body[k]
    m = re.match(r'(and|bic|orr)\s+%s, (\w+), (.+)$' % reg, p)
    if not m:
        return 0, 0                        # ldrh of the old value, or unknown
    op, src, rhs = m.groups()
    km, kv = _bits(body, k, src, words, fr, depth + 1)
    im = re.match(_IMM + '$', rhs)
    if im:
        om, ov = full, int(im.group(1), 0) & full
    else:
        r2 = re.match(r'(\w+)(?:, lsl #(\d+))?$', rhs)
        if not r2:
            return 0, 0
        om, ov = _bits(body, k, r2.group(1), words, fr, depth + 1)
        sh = int(r2.group(2) or 0)
        om, ov = (om << sh | ((1 << sh) - 1)) & full, (ov << sh) & full
    if op == 'orr':
        ones = ov & om                     # known 1s from the operand
        zeros = (~ov) & om & km & ~kv      # known 0 in both
        return (ones | zeros | (km & kv)) & full, (kv | ones) & full
    if op == 'and':
        zeros = (~ov) & om                 # cleared by a known 0
        both = km & om
        return (zeros | both) & full, (kv & ov & both) & full
    # bic
    zeros = ov & om
    keep = km & om & ~ov
    return (zeros | keep) & full, (kv & keep) & full

def _changed(body, j, reg, load, words, fr, depth=0):
    """Mask of bits of reg just before body[j] that may differ from the
    halfword `load` ('ldrh rX, [base, #off]' operands) read earlier; 0xFFFF
    when the chain does not start from that read."""
    full = 0xFFFF
    if depth > 12:
        return full
    k = j - 1
    while k >= 0 and body[k] != 'LABEL':
        p = body[k]
        if re.match(r'(bl|blx)\b', p) and reg in ('r0', 'r1', 'r2', 'r3', 'ip'):
            return full
        if msgrefs.writes(p, reg):
            break
        k -= 1
    else:
        return full
    if k < 0 or body[k] == 'LABEL':
        return full
    p = body[k]
    m = re.match(r'ldrh\s+%s, \[(\w+)(?:, #(0x[0-9a-f]+|\d+))?\]$' % reg, p)
    if m:
        b = msgrefs.trace(body, k, m.group(1), words, fr)
        a = b[1] + int(m.group(2) or '0', 0) if b and b[0] == 'const' else None
        return 0 if a is not None and a == load else full
    m = re.match(r'(and|bic|orr)\s+%s, (\w+), (.+)$' % reg, p)
    if not m:
        return full
    op, src, rhs = m.groups()
    ch = _changed(body, k, src, load, words, fr, depth + 1)
    im = re.match(_IMM + '$', rhs)
    if im:
        v = int(im.group(1), 0) & full
        return ch | ((~v & full) if op == 'and' else v)
    r2 = re.match(r'(\w+)(?:, lsl #(\d+))?$', rhs)
    if not r2 or op != 'orr':
        return full
    om, ov = _bits(body, k, r2.group(1), words, fr, depth + 1)
    sh = int(r2.group(2) or 0)
    om, ov = (om << sh | ((1 << sh) - 1)) & full, (ov << sh) & full
    return ch | (full & ~(om & ~ov))       # bits that may be set by the operand

def char_bases(mods=None):
    """[(module, fn, engine, bg, char base or None)] for every BGxCNT store
    that may change the char base bits (2-5); None when the new value is
    not known. Stores that keep those bits (priority updates read the
    register, change bits 0-1 and write it back) are left out."""
    out = []
    for m in mods or all_modules():
        words, funcs = parsed(m)
        for name, body in funcs:
            fr = msgrefs.frame(body)
            for i, ins in enumerate(body):
                mm = re.match(r'strh\s+(\w+), \[(\w+)(?:, #(0x[0-9a-f]+|\d+))?\]$', ins)
                if not mm:
                    continue
                b = msgrefs.trace(body, i, mm.group(2), words, fr)
                if not b or b[0] != 'const':
                    continue
                a = b[1] + int(mm.group(3) or '0', 0)
                if a not in BGCNT:
                    continue
                if not _changed(body, i, mm.group(1), a, words, fr) & 0x3C:
                    continue
                km, v = _bits(body, i, mm.group(1), words, fr)
                out.append((m, name) + BGCNT[a] + ((v >> 2) & 15 if km & 0x3C == 0x3C else None,))
    return out

def bg_controls(mods=None):
    """[(module, fn, index, engine, bg, known mask, value)] for every halfword
    store to a BGxCNT register (0x04000008-0E main, 0x04001008-0E sub)."""
    out = []
    for m in mods or all_modules():
        words, funcs = parsed(m)
        for name, body in funcs:
            fr = msgrefs.frame(body)
            for i, ins in enumerate(body):
                mm = re.match(r'strh\s+(\w+), \[(\w+)(?:, #(0x[0-9a-f]+|\d+))?\]$', ins)
                if not mm:
                    continue
                b = msgrefs.trace(body, i, mm.group(2), words, fr)
                if not b or b[0] != 'const':
                    continue
                a = b[1] + int(mm.group(3) or '0', 0)
                if a in BGCNT:
                    km, v = _bits(body, i, mm.group(1), words, fr)
                    out.append((m, name, i) + BGCNT[a] + (km, v))
    return out

# ---- map fragments: width from the code that copies them -------------------

# Rectangle copiers into a 32-wide BG map (destination row step 0x40 bytes).
# name -> index of the argument that is the SOURCE row length in entries:
#   func_02045B4C(src, dst, w, h)              rows of w, source step w
#   func_02045B94(src, pal, dst, w, h)         the same, palette bits set
#   func_02045BFC(src, srcw, dst, w, h)        source step srcw
#   func_02045C48(src, pal, srcw, dst, w, h)   source step srcw, palette set
MAP_COPIERS = {'func_02045B4C': 2, 'func_02045B94': 3, 'func_02045BFC': 1, 'func_02045C48': 2}
# argument holding the destination (a BG map shadow buffer, below)
MAP_COPY_DST = {'func_02045B4C': 1, 'func_02045B94': 2, 'func_02045BFC': 2, 'func_02045C48': 3}
# BG map shadow buffers: 0x021A0140 + 0x1000 * i, i = 0-3 main BG0-3 and
# 4-7 sub BG0-3 (func_02051A10 and func_020549C4 copy them to the BGs)
SHADOW_MAPS = 0x021A0140

def shadow_bg(v):
    """('main'|'sub', 'BGn') of an address inside a BG map shadow buffer."""
    if v is None or not SHADOW_MAPS <= v < SHADOW_MAPS + 0x8000:
        return None
    i = (v - SHADOW_MAPS) // 0x1000
    return ('main' if i < 4 else 'sub', 'BG%d' % (i % 4))

# heap tile sets copied into a BG's char base: (src, byte offset, size)
CHAR_COPIERS = {'func_020058EC': ('main', 'BG0'), 'func_0200594C': ('sub', 'BG0'),
                'func_020059AC': ('main', 'BG1'), 'func_02005A0C': ('sub', 'BG1'),
                'func_02005A6C': ('main', 'BG2'), 'func_02005ACC': ('main', 'BG3')}

def char_copies(mods=None, found=None):
    """[(module, fn, icg path, engine, 'BGn', byte offset)] for heap tile
    sets copied with CHAR_COPIERS, offset constant."""
    found = found if found is not None else refs(mods)
    at = {(r[0], r[1], r[2]): r[5] for r in found if r[3] in HEAP_LOADS and r[4] == 0 and r[5].endswith('.icg')}
    fields = {a: p for a, p in heap_fields(mods, found).items() if p.endswith('.icg')}
    out = []
    for m in mods or all_modules():
        words, funcs = parsed(m)
        for name, body in funcs:
            fr = msgrefs.frame(body)
            for i, ins in enumerate(body):
                c = re.match(r'(?:bl|blx)\s+(\w+)$', ins)
                if not c or c.group(1) not in CHAR_COPIERS:
                    continue
                p = _heap_src(m, name, body, i, 'r0', words, fr, at, fields)
                off = msgrefs.argval(body, i, 1, words, fr)
                if p and off and off[0] == 'const':
                    out.append((m, name, p) + CHAR_COPIERS[c.group(1)] + (off[1],))
    return out
HEAP_LOADS = ('func_020325BC', 'func_02032634')

def _heap_src(m, name, body, i, reg, words, fr, at, fields, depth=0):
    """Path of the heap-loaded file reg points into at body[i]: through
    mov/add back to a heap load in this block, or to a global field that
    holds one (heap_fields)."""
    j = i - 1
    while j >= 0 and body[j] != 'LABEL' and depth < 8:
        p = body[j]
        if re.match(r'(bl|blx)\b', p):
            if reg == 'r0':
                return at.get((m, name, j))
            if reg in ('r1', 'r2', 'r3', 'ip'):
                return None
        if msgrefs.writes(p, reg):
            mm = re.match(r'mov\s+%s, (\w+)$' % reg, p)
            if mm:
                return _heap_src(m, name, body, j, mm.group(1), words, fr, at, fields, depth + 1)
            mm = re.match(r'add\s+%s, (\w+), (?:#\S+|\w+(?:, lsl #\d+)?)$' % reg, p)
            if mm:
                return _heap_src(m, name, body, j, mm.group(1), words, fr, at, fields, depth + 1)
            mm = re.match(r'ldr\s+%s, \[(\w+)(?:, #(0x[0-9a-f]+|\d+))?\]$' % reg, p)
            if mm:
                a = field_addrs(m, name, body, j, mm.group(1), words, fr,
                                this_regs(body), int(mm.group(2) or '0', 0))
                ps = {fields.get(x) for x in a or ()}
                if len(ps) == 1:
                    return ps.pop()
            return None
        j -= 1
    return None

def _dst_val(body, i, reg, words, fr, tregs, depth=0):
    """reg at body[i] as ('const', v), ('based', v) = v plus a register
    offset, ('arg', k), or None."""
    v = obj_val(body, i, reg, words, fr, tregs)
    if v and v[0] == 'const':
        return v
    a = msgrefs.trace(body, i, reg, words, fr)
    if a and a[0] == 'arg' and not (a[1] == 0 and reg in tregs):
        return a
    if depth > 6:
        return None
    j = i - 1
    while j >= 0:
        q = body[j]
        if q == 'LABEL' or re.match(r'(b|bx)\b', q) or (re.match(r'(bl|blx)\b', q) and reg in ('r0', 'r1', 'r2', 'r3', 'ip', 'lr')):
            break
        if _writes_any(q, reg):
            m = re.match(r'mov\s+%s, (\w+)$' % reg, q)
            if m:
                return _dst_val(body, j, m.group(1), words, fr, tregs, depth + 1)
            m = re.match(r'add\s+%s, (\w+), #(0x[0-9a-f]+|\d+)$' % reg, q)
            if m:
                b = _dst_val(body, j, m.group(1), words, fr, tregs, depth + 1)
                return (b[0], b[1] + int(m.group(2), 0)) if b and b[0] in ('const', 'based') else None
            m = re.match(r'add\s+%s, (\w+), (\w+)(?:, lsl #\d+)?$' % reg, q)
            if m:
                for base in (m.group(1), m.group(2)):
                    b = _dst_val(body, j, base, words, fr, tregs, depth + 1)
                    if b and b[0] in ('const', 'based'):
                        return ('based', b[1])
            return None
        j -= 1
    c = _single_const(body, i, reg, words)
    if c is not None:
        return ('const', c)
    if a and a[0] == 'arg':
        return a
    return None

_COND = r'(?:eq|ne|cs|cc|hs|lo|mi|pl|vs|vc|hi|ls|ge|lt|gt|le)'
_preds_cache = {}

def _preds(mod, fn):
    """index -> instruction indices control can come from (fall-through,
    branches to a label, entries of an `add pc, pc, rX` jump table)."""
    key = (mod, fn)
    if key in _preds_cache:
        return _preds_cache[key]
    raw = _raw_body(mod, fn) or []
    at = {q: k for k, q in enumerate(raw) if q.startswith('.L')}
    preds = {k: [] for k in range(len(raw))}
    table = None
    for k, q in enumerate(raw):
        if re.match(r'add\w*\s+pc, pc, ', q):
            table = k
            continue
        if table is not None and re.match(r'b\s+\.L', q):
            preds[k].append(table)           # a jump-table entry
        elif not q.startswith('.L'):
            table = None
        nxt = k + 1
        uncond = (re.match(r'b\s+\S+$', q) or re.match(r'bx\s', q) or
                  re.match(r'(pop|ldm\w*)\s.*\bpc\b', q) and not re.match(r'(pop|ldm)' + _COND, q) or
                  re.match(r'(mov|ldr)\s+pc\b', q))
        if nxt < len(raw) and not uncond:
            preds[nxt].append(k)
        m = re.match(r'b' + _COND + r'?\s+(\.L\w+)$', q)
        if m and m.group(1) in at:
            preds[at[m.group(1)]].append(k)
    _preds_cache[key] = preds
    return preds

def reach_vals(mod, fn, i, reg, depth=0, seen=None):
    """Set of values reg can hold just before instruction i, over every
    path through fn: ('const', v), ('based', v) (v plus a register offset),
    ('arg', k) for an argument register untouched since entry, or None for
    anything else."""
    raw = _raw_body(mod, fn) or []
    words, _ = parsed(mod)
    preds = _preds(mod, fn)
    seen = set() if seen is None else seen
    out, todo = set(), [(i, reg)]
    while todo:
        k, r = todo.pop()
        if (k, r) in seen:
            continue
        seen.add((k, r))
        ps = preds.get(k, [])
        if not ps:
            out.add(('arg', int(r[1])) if r in ('r0', 'r1', 'r2', 'r3') and k == 0 else None)
            continue
        for j in ps:
            q = raw[j]
            if re.match(r'(bl|blx)\b', q) and r in ('r0', 'r1', 'r2', 'r3', 'ip', 'lr'):
                out.add(None)
                continue
            if q.startswith('.L') or not _writes_any(q, r):
                todo.append((j, r))
                continue
            op = q.split()[0]
            if re.match(r'(mov|add|ldr|mvn|sub|orr|and|bic|lsl|lsr|asr|mul|mla|ldrh|ldrb|ldrsh|ldrsb)' + _COND + r'$', op):
                todo.append((j, r))             # conditional: the old value may survive
            out |= _def_val(mod, fn, raw, j, r, words, depth)
    return out

def _def_val(mod, fn, raw, j, r, words, depth):
    q = raw[j]
    if depth > 8:
        return {None}
    m = re.match(r'mov\w*\s+%s, #(0x[0-9a-f]+|\d+)$' % r, q)
    if m:
        return {('const', int(m.group(1), 0))}
    m = re.match(r'ldr\w*\s+%s, (\w*data_[0-9A-F]+)$' % r, q)
    if m and m.group(1) in words:
        return {('const', words[m.group(1)])}
    m = re.match(r'mov\w*\s+%s, (\w+)$' % r, q)
    if m:
        return reach_vals(mod, fn, j, m.group(1), depth + 1)
    m = re.match(r'add\w*\s+%s, (\w+), #(0x[0-9a-f]+|\d+)$' % r, q)
    if m:
        return {(v[0], v[1] + int(m.group(2), 0)) if v and v[0] in ('const', 'based') else None
                for v in reach_vals(mod, fn, j, m.group(1), depth + 1)}
    m = re.match(r'add\w*\s+%s, (\w+), (\w+)(?:, lsl #\d+)?$' % r, q)
    if m:
        a = reach_vals(mod, fn, j, m.group(1), depth + 1)
        b = reach_vals(mod, fn, j, m.group(2), depth + 1)
        for x, y in ((a, b), (b, a)):
            if x and all(v and v[0] in ('const', 'based') for v in x):
                return {('based', v[1]) for v in x}
        return {None}
    return {None}

def dest_bg(m, name, body, i, reg, words, fr, depth=0):
    """(engine, 'BGn') of the shadow buffer a copy at body[i] writes to
    (reg is its destination), or None. A constant base plus a register
    offset names the buffer holding the base: a buffer is 0x1000 bytes,
    the largest map it holds, so a position in that map stays inside it.
    A destination passed in as an argument is resolved at every call site,
    which must all agree."""
    v = _dst_val(body, i, reg, words, fr, this_regs(body))
    if v and v[0] in ('const', 'based'):
        return shadow_bg(v[1])
    if not v:
        # every definition that can reach the copy, over all paths
        vals = reach_vals(m, name, i, reg)
        bgs = {shadow_bg(x[1]) if x and x[0] in ('const', 'based') else None for x in vals}
        if len(bgs) == 1 and None not in bgs:
            return bgs.pop()
        args = {x for x in vals if x and x[0] == 'arg'}
        if len(args) != 1 or len(vals) != 1:
            return None
        v = args.pop()
    if v[0] != 'arg' or depth >= 2 or address_taken(name):
        return None
    got = set()
    for cm, c in callmap().get(name, ()):
        cw, cfuncs = parsed(cm)
        for cn, cb in cfuncs:
            if cn != c:
                continue
            cfr = msgrefs.frame(cb)
            for j, ins in enumerate(cb):
                if re.match(r'(?:bl|blx)\s+%s$' % re.escape(name), ins):
                    if v[1] < 4:
                        got.add(dest_bg(cm, cn, cb, j, 'r%d' % v[1], cw, cfr, depth + 1))
                    else:
                        a = msgrefs.stack_arg(cb, j, v[1], cw)
                        got.add(shadow_bg(a[1]) if a and a[0] == 'const' else None)
    return got.pop() if len(got) == 1 else None

def fragment_widths(mods=None, found=None):
    """{isc path: [(width or None, module, fn, (engine, 'BGn') or None)]}
    for every MAP_COPIERS call whose source traces back to a heap-loaded
    .isc; the last item is the BG whose shadow map is the destination."""
    found = found if found is not None else refs(mods)
    at = {(r[0], r[1], r[2]): r[5] for r in found if r[3] in HEAP_LOADS and r[4] == 0 and r[5].endswith('.isc')}
    fields = {a: p for a, p in heap_fields(mods, found).items() if p.endswith('.isc')}
    out = {}
    for m in mods or all_modules():
        words, funcs = parsed(m)
        for name, body in funcs:
            fr = msgrefs.frame(body)
            for i, ins in enumerate(body):
                c = re.match(r'(?:bl|blx)\s+(\w+)$', ins)
                if not c or c.group(1) not in MAP_COPIERS:
                    continue
                p = _heap_src(m, name, body, i, 'r0', words, fr, at, fields)
                if p:
                    w = msgrefs.argval(body, i, MAP_COPIERS[c.group(1)], words, fr)
                    k = MAP_COPY_DST[c.group(1)]
                    out.setdefault(p, []).append((w[1] if w and w[0] == 'const' else None, m, name,
                                                  dest_bg(m, name, body, i, 'r%d' % k, words, fr) if k < 4 else None))
    return out
