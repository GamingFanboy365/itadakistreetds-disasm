#!/usr/bin/env python3
"""Extract Itadaki Street DS graphics from an extracted ROM into PNG files.

usage: assets.py <extract_dir> <out_dir> [--only bg,obj,arc,font,cards,tex]

Bring your own ROM: run `make extract` first. Everything is written under
<out_dir> (normally build/assets, which git ignores). Nothing extracted is
ever part of the repository.

  bg    .icg tiles + .icl palette + .isc maps   -> tile sheets and screens
  obj   .knce cells/animations + .knch tiles    -> one PNG per cell (metasprite),
                                                   one GIF per animation
  arc   .arc / dl/*.ca / pack .bin containers   -> entries (Nitro 3D files by magic, others .bin)
  font  the two ARM9 message fonts              -> glyph sheets
  tex   textures of the Nitro 3D files (loose and in containers) and
        masu/*.tximg                            -> one PNG per texture

None of these files says which tiles, palette and map go together. The game
loads them with separate calls, so the pairing is taken from the code
(tools/gfxrefs.py): palette RAM is rebuilt from each scene function's palette
loads, and a sprite or map is drawn with the palette of the engine the same
function loads it to. Output goes to
  <out_dir>/verified/    colours and layout proven from the code (the exact
                         rules are in docs/formats/graphics.md)
  <out_dir>/unverified/  anything else: palette guessed from file names, or a
                         traced palette with something unproven; colours the
                         code never loads are drawn magenta
3D textures (tex) are the exception: a Nitro model names the palette of each
texture in its own material table, so a texture paired with exactly one palette
there (or a direct-colour one) goes to verified/tex/; a palette matched by name
only, or none, goes to unverified/tex/ (grey indices when there is none).
The source of every palette and the reason for every tier are in
<out_dir>/manifest.txt.
Tile sheets (*.tiles.png) show raw colour indices in grey.
Formats: docs/formats/graphics.md, docs/formats/font.md.
"""
import argparse, collections, glob, os, re, struct, sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ndscomp  # noqa: E402

# ---------------------------------------------------------------- basics

def read_palette(data):
    """BGR555 -> list of (r, g, b)."""
    pal = []
    for i in range(0, len(data) - 1, 2):
        c = struct.unpack_from('<H', data, i)[0]
        r, g, b = c & 31, (c >> 5) & 31, (c >> 10) & 31
        pal.append((r << 3 | r >> 2, g << 3 | g >> 2, b << 3 | b >> 2))
    return pal or [(0, 0, 0)]

GREY16 = [(i * 17, i * 17, i * 17) for i in range(16)]
GREY256 = [(i, i, i) for i in range(256)]

def tile_pixels(data, off, bpp):
    """8x8 tile at byte offset -> 64 colour indices (row major)."""
    if bpp == 4:
        b = data[off:off + 32].ljust(32, b'\0')
        return [(b[i >> 1] >> 4) if i & 1 else (b[i >> 1] & 15) for i in range(64)]
    return list(data[off:off + 64].ljust(64, b'\0'))

MAGENTA = (255, 0, 255)

class Missing:
    """Counts pixels drawn with a palette entry the code never loads, and
    8bpp OBJ pixels whose extended palette could not be traced."""
    n = 0
    ext = 0
    outside = 0     # map cells whose tile is not in the tile set drawn

class Pal(list):
    """256 colours of a palette region, plus the engine's OBJ extended
    palettes (16 slots x 256) when the scene uploads them, else None."""
    ext = None

def colour(pal, idx):
    c = pal[idx % len(pal)]
    if c is None:
        Missing.n += 1
        return MAGENTA
    return c

def stem(name):
    s = os.path.splitext(os.path.basename(name))[0]
    for p in ('v64_', 'v128_', 'trans_'):
        if s.startswith(p):
            s = s[len(p):]
    return s

def best_match(name, candidates):
    """Candidate whose stem shares the longest prefix with name's stem."""
    s = stem(name)
    def score(c):
        t = stem(c); n = 0
        while n < min(len(s), len(t)) and s[n] == t[n]:
            n += 1
        return (n, -abs(len(t) - len(s)))
    best = max(candidates, key=score, default=None)
    return best if best is not None and score(best)[0] > 0 else None

class Manifest:
    def __init__(self):
        self.lines = []
    def add(self, kind, path, note):
        self.lines.append('%-5s %-60s %s' % (kind, path, note))

# ---------------------------------------------------------------- backgrounds

def map_size(entries, path):
    """(width, height, how)."""
    n = len(entries)
    fixed = {768: (32, 24), 1024: (32, 32), 512: (32, 16), 2048: (64, 32), 4096: (64, 64)}
    if n in fixed:
        return fixed[n] + ('screen',)
    # fragment: the tile below is usually +0x20 in a 32-tile-wide tile sheet
    best, bw = -1, None
    for w in range(2, min(n, 64) + 1):
        if n % w:
            continue
        sc = sum(1 for i in range(n - w)
                 if (entries[i] & 0x3FF) and (entries[i + w] & 0x3FF) - (entries[i] & 0x3FF) == 0x20)
        if sc > best:
            best, bw = sc, w
    if bw is None:
        return n, 1, 'one row (no width fits)'
    return bw, n // bw, 'width inferred'

def screen_blocks(entries, w, h):
    """64-wide maps are stored as 32x32 blocks; reorder to row major."""
    if w <= 32:
        return entries
    out = [0] * (w * h)
    for i, e in enumerate(entries):
        blk, r = divmod(i, 1024)
        bx, by = blk % (w // 32), blk // (w // 32)
        y, x = divmod(r, 32)
        out[(by * 32 + y) * w + bx * 32 + x] = e
    return out

def draw_map(entries, w, h, tiles, pal, bpp, ext8=False, base=0):
    """base: byte offset from the BG's char base where the tile set was
    copied; cells naming a tile outside the set are left blank and counted."""
    img = Image.new('RGBA', (w * 8, h * 8), (0, 0, 0, 0))
    px = img.load()
    tsz = 32 if bpp == 4 else 64
    for i, e in enumerate(entries[:w * h]):
        t, hf, vf, p = e & 0x3FF, e >> 10 & 1, e >> 11 & 1, e >> 12
        t -= base // tsz
        if t < 0 or (t + 1) * tsz > len(tiles):
            Missing.outside += 1
            continue
        pix = tile_pixels(tiles, t * tsz, bpp)
        ox, oy = (i % w) * 8, (i // w) * 8
        for y in range(8):
            for x in range(8):
                v = pix[y * 8 + x]
                if v:
                    c = colour(pal, (p * 16 + v) if bpp == 4 else (p * 256 + v) if ext8 else v)
                    px[ox + (7 - x if hf else x), oy + (7 - y if vf else y)] = c + (255,)
    return img

def tile_sheet(tiles, pal, bpp, cols=32):
    tsz = 32 if bpp == 4 else 64
    n = len(tiles) // tsz
    rows = max(1, (n + cols - 1) // cols)
    img = Image.new('RGBA', (cols * 8, rows * 8), (0, 0, 0, 0))
    px = img.load()
    for t in range(n):
        pix = tile_pixels(tiles, t * tsz, bpp)
        ox, oy = (t % cols) * 8, (t // cols) * 8
        for k, v in enumerate(pix):
            if v:
                px[ox + k % 8, oy + k // 8] = colour(pal, v) + (255,)
    return img

def guess_bpp(maps, tiles):
    """4 unless the maps only make sense as 8bpp."""
    ents = [e for m in maps for e in m]
    if not ents:
        return 4, 'no map: assumed 4bpp'
    if any(e >> 12 for e in ents):
        return 4, '4bpp (maps use palette bits)'
    mx = max(e & 0x3FF for e in ents)
    if (mx + 1) * 64 > len(tiles):
        return 4, '4bpp (8bpp would overrun the tiles)'
    return 4, 'assumed 4bpp (maps also fit 8bpp)'

class CodeTrace:
    """Palette RAM per scene function, rebuilt from the loader calls."""
    REGIONS = ['bg_main', 'obj_main', 'bg_sub', 'obj_sub']   # 0x05000000 + 0x200 * i
    # callee: (path arg, destination arg, file-offset arg, size arg)
    LOADERS = {'File_LoadTo': (0, 1, None, None),   # whole file -> dest
               'File_LoadRangeTo': (0, 2, 1, 3),         # file[off:off+size] -> dest
               'File_LoadToMax': (0, 1, None, 2)}      # file[:size] -> dest

    def __init__(self, src):
        import gfxrefs
        self.src = src
        self.refs = gfxrefs.refs()
        self.byfn = collections.defaultdict(list)
        for r in self.refs:
            self.byfn[(r[0], r[1])].append(r)
        # palette copies from heap buffers kept in global fields (the board)
        self.heap = collections.defaultdict(list)
        for m, c, i, dest, p, size in gfxrefs.heap_palette_copies(found=self.refs):
            self.heap[(m, c)].append((i, dest, p, 0, size))
        fns = set(self.byfn) | set(self.heap)
        self.pal = {fn: self._palram(self.byfn.get(fn, []), self.heap.get(fn, [])) for fn in fns}
        self.callers = gfxrefs.callers()
        self._runtime_colours(gfxrefs.runtime_writes(callmap=self.callers))
        self.ext = self._extram(gfxrefs.ext_loads(found=self.refs))
        self.frag = gfxrefs.fragment_widths(found=self.refs)
        # BGxCNT values that set the colour mode and size bits
        self.cnt = collections.defaultdict(set)
        for m, c, i, eng, bg, km, v in gfxrefs.bg_controls():
            if km & 0xE080 == 0xE080:
                self.cnt[((m, c), eng, bg)].add(v & 0xE0BC)
        # modules that ever map a VRAM bank as a BG extended palette
        self.cbw = collections.defaultdict(list)       # BGxCNT char-base stores
        for m, c, eng, bg, v in gfxrefs.char_bases():
            self.cbw[(m, c)].append((eng, bg, v))
        self._reach = {}
        self.bg_ext_mods = {m for f in ('GX_SetBankForBGExtPltt', 'GX_SetBankForSubBGExtPltt')
                            for m, _ in self.callers.get(f, ())}
        self.callees = collections.defaultdict(set)     # callee -> {callers}
        for callee, cs in self.callers.items():
            for c in cs:
                self.callees[callee].add(c)

    BANKS_OFF = ('Vram_DisableAndClearAll', 'Vram_DisableAllBanks')   # all VRAM banks disabled

    def map_shape(self, path, n):
        """(w, h, how) when every traced copy of this map (MAP_COPIERS)
        reads it in rows of one constant width that divides its size."""
        uses = self.frag.get(path)
        if not uses:
            return None
        ws = {u[0] for u in uses}
        if len(ws) != 1 or None in ws:
            return None
        w = ws.pop()
        if not w or n % w:
            return None
        return w, n // w, 'width %d from the copy in %s:%s' % (w, uses[0][1], uses[0][2])

    def bgcnt(self, fn, eng, bg):
        """(BGxCNT value, note) the scene fn sets for that BG (its own write,
        else the one value all its callers that write it agree on), or None."""
        v = self.cnt.get((fn, eng, bg))
        if v:
            return (v.copy().pop(), '%s:%s' % fn) if len(v) == 1 else None
        up = [c for c in self.callers.get(fn[1], ()) if self.cnt.get((c, eng, bg))]
        vals = set().union(*[self.cnt[(c, eng, bg)] for c in up]) if up else set()
        if len(vals) == 1:
            return vals.pop(), '%s:%s (calls %s)' % (up[0][0], up[0][1], fn[1])
        if up:
            return None
        # else the stores in the scene set-up around fn (see near)
        names = self.near(fn)
        hits = [k for k in self.cnt if k[1] == eng and k[2] == bg and k[0][1] in names]
        vals = set().union(*[self.cnt[k] for k in hits]) if hits else set()
        if len(vals) == 1:
            return vals.pop(), '%s:%s (near %s)' % (hits[0][0][0], hits[0][0][1], fn[1])
        if hits:
            return None
        # else the one value every store in the module (and the arm9 code it
        # reaches) gives
        fs = {f for f in self.cbw if f[0] == fn[0]} | self._arm9_reach(fn[0])
        hits = [k for k in self.cnt if k[1] == eng and k[2] == bg and (k[0][0] == fn[0] or k[0] in fs)]
        vals = set().union(*[self.cnt[k] for k in hits]) if hits else set()
        if len(vals) == 1:
            return vals.pop(), 'every store in %s' % fn[0]
        return None

    def near(self, fn):
        """Names of fn, the functions that call it (two levels up), and the
        functions those call: the scene set-up fn runs in."""
        # breadth first, so a function reached at depth 1 and 2 is expanded
        # at depth 1 whatever order the callers are listed in
        anc, level = {fn}, [fn]
        for _ in range(2):
            level = [c for f in level for c in self.callers.get(f[1], ()) if c not in anc]
            anc.update(level)
        return {f[1] for f in anc} | {callee for callee, cs in self.callees.items() if cs & anc}

    def _arm9_reach(self, mod):
        """arm9 functions reached from mod's code (up to 4 calls deep)."""
        if mod not in self._reach:
            out = set()
            for f in {f for f, _ in self.cbw.items() if f[0] == 'arm9'}:
                # breadth first, so the depth limit does not depend on the
                # order the callers are listed in
                seen, level = {f[1]}, [f[1]]
                for _ in range(5):
                    nxt = []
                    for g in level:
                        for m, c in self.callers.get(g, ()):
                            if m == mod:
                                out.add(f)
                            if c not in seen:
                                seen.add(c); nxt.append(c)
                    level = nxt
            self._reach[mod] = out
        return self._reach[mod]

    def reaches(self, fn, mod):
        """Can code of module mod run arm9 function fn? Through direct
        calls, or through functions that take the address of a data block
        naming fn or a caller (gfxrefs.pointer_users), up to 8 deep; a
        pointer whose block no function loads counts as reachable."""
        import gfxrefs
        key = (fn, mod)
        if key not in self._reach:
            seen, todo, hit = set(), [(fn[1], 0)], False
            while todo and not hit:
                g, d = todo.pop()
                if g in seen or d > 8:
                    continue
                seen.add(g)
                users = gfxrefs.pointer_users(g)     # pointer calls
                if users is None:
                    hit = True
                for m, c in sorted(set(self.callers.get(g, ())) | (users or set())):
                    if m == mod:
                        hit = True
                    todo.append((c, d + 1))
            self._reach[key] = hit
        return self._reach[key]

    def char_base(self, fns, eng, bg):
        """(char base, note) of BGn on eng in the scene of fns (functions
        of one scene): the one value the BGxCNT stores near them (see near)
        give, else the one value every store in their module and the arm9
        code it reaches gives."""
        names = set().union(*[self.near(f) for f in fns])
        vals = {v for f, ws in self.cbw.items() if f[1] in names
                for e, b, v in ws if e == eng and b == bg}
        how = 'stores near %s' % '/'.join(sorted({f[1] for f in fns}))
        mods = {f[0] for f in fns}
        if not vals and len(mods) == 1:
            mod = mods.pop()
            fs = [f for f in self.cbw if f[0] == mod] + sorted(self._arm9_reach(mod))
            vals = {v for f in fs for e, b, v in self.cbw[f] if e == eng and b == bg}
            how = 'every store in %s' % mod
        if len(vals) == 1 and None not in vals:
            return vals.pop(), how
        return None

    # BG mode setters: GX_SetGraphicsMode(r0 << 16 | r1 | r2 << 3 into DISPCNT,
    # bits 0-3 and 16-19 cleared first) for the main engine, and
    # GXS_SetGraphicsMode(mode) for the sub engine (DISPCNT bits 0-2)
    MODE_SET = {'main': ('GX_SetGraphicsMode', 1), 'sub': ('GXS_SetGraphicsMode', 0)}
    # BGs that are text BGs in each BG mode (GBATEK, DS Video BG Modes)
    TEXT_BGS = {0: (0, 1, 2, 3), 1: (0, 1, 2), 2: (0, 1), 3: (0, 1, 2), 4: (0, 1), 5: (0, 1)}

    def bg_mode(self, fns, eng):
        """(BG mode, note) set in the scene of fns (near them, else the one
        value every call in their module gives), or None."""
        import gfxrefs
        setter, k = self.MODE_SET[eng]
        sites = gfxrefs.args_at_callers(setter, k, self.callers, depth=1)
        names = set().union(*[self.near(f) for f in fns])
        vals = {a[1] if a else None for m, c, a in sites if c in names}
        how = 'set near %s' % '/'.join(sorted({f[1] for f in fns}))
        mods = {f[0] for f in fns}
        if not vals and len(mods) == 1:
            mod = mods.pop()
            vals = {a[1] if a else None for m, c, a in sites if m == mod}
            how = 'every call in %s' % mod
        if len(vals) == 1 and None not in vals:
            return vals.pop() & 7, how
        return None

    def text_bg(self, fn, eng, bg):
        """Note if BG bg of eng is a text BG in scene fn (BG0/BG1 always are
        in 2D; BG2/BG3 by the traced BG mode), else None."""
        if bg in (0, 1):
            return 'text BG'
        md = self.bg_mode({fn}, eng)
        if md and bg in self.TEXT_BGS.get(md[0], ()):
            return 'BG mode %d (%s): BG%d is a text BG' % (md[0], md[1], bg)
        return None

    def same_chars(self, fl, eng, bgl, fc, bgd):
        """Note if BG bgd shows the char base BG bgl had when the tile set
        was loaded: the scene is that of fl (tile set and map loads) and fc
        (the copy), taken together."""
        if bgl == bgd:
            return 'same BG'
        a, b = self.char_base({fl, fc}, eng, bgl), self.char_base({fl, fc}, eng, bgd)
        if a and b and a[0] == b[0]:
            return 'BG%d and BG%d share char base %d (%s)' % (bgl, bgd, a[0], a[1])
        return None

    def bg_ext_on(self, fn, eng):
        """Evidence that BG extended palettes are on in scene fn: fn or a
        function that calls it (two levels up), or a function one of those
        calls, maps a bank with GX_SetBankFor(Sub)BGExtPltt(non-zero
        constant), which sets the DISPCNT ext-palette bit (bit 30), and none
        of them maps bank 0."""
        import gfxrefs
        setter = 'GX_SetBankForBGExtPltt' if eng == 'main' else 'GX_SetBankForSubBGExtPltt'
        anc, todo = set(), [(fn, 0)]
        while todo:
            f, d = todo.pop()
            if f in anc:
                continue
            anc.add(f)
            if d < 2:
                todo += [(c, d + 1) for c in self.callers.get(f[1], ())]
        near = {f[1] for f in anc} | {callee for callee, cs in self.callees.items() if cs & anc}
        # GX_EndLoadBGExtPltt / GX_EndLoadOBJExtPltt / GXS_EndLoadOBJExtPltt only map back the bank
        # GX_ResetBankFor*ExtPltt returned before an upload: no change
        restore = ('GX_EndLoadBGExtPltt', 'GX_EndLoadOBJExtPltt', 'GXS_EndLoadOBJExtPltt')
        vals = [(m, c, a) for m, c, a in gfxrefs.args_at_callers(setter, 0, self.callers, depth=0)
                if c in near and c not in restore]
        if vals and all(a and a[1] for _, _, a in vals):
            return '%s:%s maps bank %#x as the %s BG ext palette' % (vals[0][0], vals[0][1], vals[0][2][1], eng)
        return None

    def bg_ext_off(self, fn):
        """Evidence that 8bpp BGs in scene fn use normal palette RAM: its
        module never maps a BG extended palette bank, and fn or a function
        that calls it (two levels up) disables every VRAM bank first."""
        if fn[0] in self.bg_ext_mods:
            return None
        todo, seen = [(fn, 0)], set()
        while todo:
            f, d = todo.pop()
            if f in seen:
                continue
            seen.add(f)
            for m, c in self.callers.get(self.BANKS_OFF[0], ()) + self.callers.get(self.BANKS_OFF[1], ()):
                if (m, c) == f:
                    return '%s:%s disables all VRAM banks; %s never maps a BG ext palette' % (m, c, fn[0])
            if d < 2:
                todo += [(c, d + 1) for c in self.callers.get(f[1], ())]
        return None

    def _runtime_colours(self, traced):
        """Palette entries the code rewrites at run time become unknown in
        every function of the modules that can run the writer: the traced
        shared writers
        (gfxrefs.runtime_writes) and config/asset_rules.txt runtime-colours.
        Module-wide is coarser than the scene, so it can only make output
        unverified, never colour it wrongly."""
        # a writer counts against its own module and every module whose code
        # calls it, directly or through other functions (shared arm9 helpers
        # such as the message box run inside any scene)
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        p = os.path.join(root, 'config', 'asset_rules.txt')
        rules = [line.split('#')[0].split() for line in open(p, encoding='utf-8')] if os.path.exists(p) else []
        # runtime-scope <module:fn> in=<prefix>[,...]: a traced writer that
        # can only run inside one scene
        scoped = {tuple(f[1].split(':', 1)): tuple(f[2][3:].split(','))
                  for f in rules if len(f) == 3 and f[0] == 'runtime-scope' and ':' in f[1] and f[2].startswith('in=')}
        marks = []
        for m, fn, region, first, n, _ in traced:
            if (m, fn) in scoped:
                marks.append((m, region, first, n, scoped[(m, fn)]))
                continue
            mods, todo, seen = {m}, [fn], set()
            while todo:
                f = todo.pop()
                if f in seen:
                    continue
                seen.add(f)
                for cm_, c in self.callers.get(f, ()):
                    mods.add(cm_)
                    todo.append(c)
            marks += [(x, region, first, n, None) for x in sorted(mods)]
        for f in rules:
            if len(f) not in (5, 6) or f[0] != 'runtime-colours':
                continue
            # optional 6th field in=<prefix>[,<prefix>...]: the writer runs
            # only in the scene whose functions have these name prefixes
            scope = tuple(f[5][3:].split(',')) if len(f) == 6 and f[5].startswith('in=') else None
            if len(f) == 6 and scope is None:
                continue
            s0, s1 = (int(x) for x in f[3].split('-'))
            c0, c1 = (int(x) for x in f[4].split('-'))
            for slot in range(s0, s1 + 1):
                marks.append((f[1], f[2], slot * 16 + c0, c1 - c0 + 1, scope))
        for mod, region, first, n, scope in marks:
            for fn, pr in self.pal.items():
                if scope is not None and not fn[1].startswith(scope):
                    continue
                if fn[0] == mod and pr and pr.get(region):
                    for e in range(first, min(first + n, 256)):
                        pr[region][e] = None

    def path(self, p):
        return os.path.join(self.src, p.lstrip('/'))

    @staticmethod
    def const(a):
        return a[1] if a and a[0] == 'const' else None

    def _palram(self, rs, extra=()):
        """Palette RAM after a function's loads, in code order. rs: gfxrefs
        refs of the function; extra: (index, dest, path, offset, size|None)."""
        ram, mask, loads = bytearray(0x800), bytearray(0x800), []
        items = list(extra)
        for m, c, i, callee, k, p, args in rs:
            spec = self.LOADERS.get(callee)
            if not spec or k != spec[0]:
                continue
            d = self.const(args[spec[1]])
            off = 0 if spec[2] is None else self.const(args[spec[2]])
            size = None if spec[3] is None else self.const(args[spec[3]])
            if off is None or (spec[3] is not None and size is None):
                continue
            items.append((i, d, p, off, size))
        for i, d, p, off, size in sorted(items, key=lambda t: t[0]):
            if d is None or not 0x05000000 <= d < 0x05000800:
                continue
            try:
                data = open(self.path(p), 'rb').read()
            except OSError:
                continue
            o = d - 0x05000000
            n = min(len(data) - off if size is None else min(size, len(data) - off), 0x800 - o)
            ram[o:o + n] = data[off:off + n]
            mask[o:o + n] = b'\1' * n
            loads.append('%s[%#x:+%#x]->%#x' % (os.path.basename(p), off, n, d))
        if not loads:
            return None
        out = {'loads': loads}
        for r, name in enumerate(self.REGIONS):
            cols = []
            for j in range(256):
                o = r * 0x200 + 2 * j
                if mask[o]:
                    v = ram[o] | ram[o + 1] << 8
                    cr, cg, cb = v & 31, (v >> 5) & 31, (v >> 10) & 31
                    cols.append((cr << 3 | cr >> 2, cg << 3 | cg >> 2, cb << 3 | cb >> 2))
                else:
                    cols.append(None)
            out[name] = cols if any(cols) else None
        return out

    @staticmethod
    def _rgb(v):
        r, g, b = v & 31, (v >> 5) & 31, (v >> 10) & 31
        return (r << 3 | r >> 2, g << 3 | g >> 2, b << 3 | b >> 2)

    def _extram(self, loads):
        """{fn: {'ext_obj_main'|'ext_obj_sub'|'ext_bg_main': [colour|None]}}"""
        size = {'ext_obj_main': 0x2000, 'ext_obj_sub': 0x2000, 'ext_bg_main': 0x8000}
        res = collections.defaultdict(dict)
        for m, c, region, p, off, n in loads:
            try:
                data = open(self.path(p), 'rb').read()
            except OSError:
                continue
            cols = res[(m, c)].setdefault(region, [None] * (size[region] // 2))
            for j in range(min(n, len(data), size[region] - off) // 2):
                cols[off // 2 + j] = self._rgb(data[2 * j] | data[2 * j + 1] << 8)
        return res

    def _lookup(self, table, fn, region, path):
        """(value, note) for region as seen by scene function fn, or None.
        Falls back to the one other function of the same module that loads
        that region (or the one that also loads files from path's folder);
        several candidates that disagree means it cannot be told, so None."""
        pr = table.get(fn)
        if pr and pr.get(region):
            return pr[region], '%s:%s' % fn
        # the scene set-up that calls fn (palette RAM is shown once set-up ends)
        up = [c for c in self.callers.get(fn[1], ()) if table.get(c) and table[c].get(region)]
        if up and len({tuple(table[c][region]) for c in up}) == 1:
            return table[up[0]][region], '%s:%s (calls %s)' % (up[0][0], up[0][1], fn[1])
        if up:
            return None                     # callers disagree
        # a function fn calls as part of its own set-up
        down = [f for f in table if table[f] and table[f].get(region) and f != fn and
                fn in self.callers.get(f[1], ())]
        if down:
            if len({tuple(table[f][region]) for f in down}) == 1:
                return table[down[0]][region], '%s:%s (called by %s)' % (down[0][0], down[0][1], fn[1])
            return None
        # another function of the same scene set-up (see near: fn's callers
        # two levels up and what they call); all such loads must agree
        names = self.near(fn)
        cands = [f for f, pr in table.items() if f[0] in (fn[0], 'arm9') and f != fn and pr and
                 pr.get(region) and f[1] in names]
        if cands and len({tuple(table[f][region]) for f in cands}) == 1:
            return table[cands[0]][region], '%s:%s (same scene set-up as %s)' % (cands[0][0], cands[0][1], fn[1])
        if cands:
            return None
        # else the functions of fn's module that load this region and also
        # load files from the folder of the file being drawn (the scene's
        # own folder); they must all agree
        folder = os.path.dirname(path)
        cands = [f for f, pr in table.items() if f[0] == fn[0] and f != fn and pr and pr.get(region) and
                 any(os.path.dirname(r[5]) == folder for r in self.byfn[f])]
        if cands and len({tuple(table[f][region]) for f in cands}) == 1:
            return table[cands[0]][region], '%s:%s (also loads files from %s/, for %s)' % (
                cands[0][0], cands[0][1], folder.lstrip('/'), fn[1])
        if cands:
            return None
        # else the one function in the whole module that loads this region
        cands = [f for f, pr in table.items() if f[0] == fn[0] and f != fn and pr and pr.get(region)]
        if len(cands) == 1:
            return table[cands[0]][region], '%s:%s (the only load of it in %s, for %s)' % (
                cands[0][0], cands[0][1], fn[0], fn[1])
        return None

    def palette_for(self, fn, region, path):
        """(Pal, note) for region as seen by scene function fn, or None.
        OBJ regions also carry that engine's extended palettes, found the
        same way (they colour 8bpp sprites while ext-palette mode is on)."""
        got = self._lookup(self.pal, fn, region, path)
        e = self._lookup(self.ext, fn, 'ext_' + region, path) if region.startswith('obj_') else None
        if got is None and e is None:
            return None
        if got is None:
            pal, note = Pal([None] * 256), 'no normal palette load found'
        else:
            pal, note = Pal(got[0]), got[1]
        if e is not None:
            pal.ext = e[0]
            note += '; ext palette %s' % e[1]
        return pal, note

    def obj_uses(self):
        """knch path -> [(scene fn, region, how)] from Knch_LoadToObjVram(knch,
        engine, ...): constant paths first, then paths the function builds
        at run time from a prefix, format or table it references."""
        import gfxrefs
        res = collections.defaultdict(list)
        for m, c, i, callee, k, p, args in self.refs:
            if callee != 'Knch_LoadToObjVram' or k != 0:
                continue
            e = self.const(args[1])
            if e is not None:
                res[p].append(((m, c), 'obj_main' if e == 1 else 'obj_sub', 'constant path'))
                continue
            # engine passed in by the caller: one use per call site, with
            # the caller as the scene
            a = gfxrefs.raw_args(m, c, i)[1]
            if a and a[0] == 'arg':
                for cm, cc, v in gfxrefs.args_at_callers(c, a[1], self.callers):
                    if v is not None and v[1] in (1, 2):
                        res[p].append(((cm, cc), 'obj_main' if v[1] == 1 else 'obj_sub',
                                       'constant path, engine %d from caller %s' % (v[1], cc)))
        # embedded-tile sprites: VRAM sized on an engine right after loading
        for m, c, p, a in gfxrefs.embedded_reserves(found=self.refs):
            if a and a[0] == 'const' and a[1] in (1, 2):
                res[p].append(((m, c), 'obj_main' if a[1] == 1 else 'obj_sub', 'embedded tiles sized on engine %d' % a[1]))
            elif a and a[0] == 'arg':
                for cm, cc, v in gfxrefs.args_at_callers(c, a[1], self.callers):
                    if v is not None and v[1] in (1, 2):
                        res[p].append(((cm, cc), 'obj_main' if v[1] == 1 else 'obj_sub',
                                       'embedded tiles sized on engine %d from caller %s' % (v[1], cc)))
        known = {'/' + p.lstrip('/').lower() for p in res}
        for m, c, e, p, how in gfxrefs.dyn_obj_loads():
            if p.lower() not in known:
                res[p].append(((m, c), 'obj_main' if e == 1 else 'obj_sub', 'path built from ' + how))
        # the file system ignores case, and some paths lack the leading '/'
        norm = collections.defaultdict(list)
        for p, v in res.items():
            norm['/' + p.lstrip('/').lower()] += v
        return norm

    def bg_uses(self):
        """icg path -> [(scene fn, region, [isc paths loaded by the same fn])]."""
        res = collections.defaultdict(list)
        for m, c, i, callee, k, p, args in self.refs:
            if not p.endswith('.icg'):
                continue
            v = [a for a in args if a and a[0] == 'vram' and a[3] == 'char']
            if v:
                maps = sorted({r[5] for r in self.byfn[(m, c)] if r[5].endswith('.isc')})
                res[p].append(((m, c), 'bg_' + v[0][1], maps, int(v[0][2][2:]),
                               v[0][4] if len(v[0]) > 4 else 0))
        return res

def bg_shape(n, cnt):
    """(w, h, how) of an n-entry map shown on a text BG whose BGxCNT is cnt:
    size 0/2 is 32 tiles wide (row major), 1/3 is 64 wide (32x32 blocks)."""
    if cnt is None or n not in (512, 768, 1024, 2048, 4096):
        return None
    if cnt >> 14 in (0, 2):
        return 32, n // 32, 'screen, BG %dx%d' % (32, 32 if cnt >> 14 == 0 else 64)
    if n == 2048 and cnt >> 14 == 1:
        return 64, 32, 'screen, BG 64x32'
    if n == 4096 and cnt >> 14 == 3:
        return 64, 64, 'screen, BG 64x64'
    return None

def render_map(path, tiles, pal, bpp, shape=None, ext8=False, base=0):
    e = list(struct.unpack('<%dH' % (os.path.getsize(path) // 2), open(path, 'rb').read()))
    w, h, how = shape or map_size(e, path)
    Missing.n = Missing.outside = 0
    img = draw_map(screen_blocks(e, w, h) if how.startswith('screen') else e, w, h, tiles, pal, bpp, ext8, base)
    return img, Missing.n, '%dx%d %s' % (w, h, how)

def bg_scene_rules(trace):
    """config/asset_rules.txt bg-scene <isc> <icg> <module:fn> <main|sub> <BGn>;
    a printf-style <isc> names every file it can produce, and <icg> then may
    use {} for the part the format filled in (the map's own stem)."""
    import gfxrefs
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = os.path.join(root, 'config', 'asset_rules.txt')
    out = []
    for line in open(p, encoding='utf-8') if os.path.exists(p) else []:
        f = line.split('#')[0].split()
        if len(f) != 6 or f[0] != 'bg-scene' or f[4] not in ('main', 'sub') or not f[5].startswith('BG'):
            continue
        mod, fn = f[3].split(':')
        maps = [f[1]]
        if '%' in f[1]:
            rx = gfxrefs.fmt_regex(f[1])
            maps = [x for x in gfxrefs.all_files() if rx.match(x)]
        for x in maps:
            icg = f[2].replace('{}', os.path.splitext(x)[0]) if '{}' in f[2] else f[2]
            out.append((x, icg, (mod, fn), 'bg_' + f[4], int(f[5][2:])))
    return out

def draw_traced_map(out, man, trace, m, icg, tiles, fn, region, bg, got, pair_ok, pair, base=0):
    pal, src_note = got
    mp = trace.path(m)
    if not os.path.exists(mp):
        return False
    e = struct.unpack('<%dH' % (os.path.getsize(mp) // 2), open(mp, 'rb').read())
    # BG0/BG1 are always text BGs in 2D; BG2/BG3 only in some BG modes
    # (traced, see text_bg); elsewhere the size bits mean other things
    tx = trace.text_bg(fn, region[3:], bg)
    cnt = trace.bgcnt(fn, region[3:], bg) if tx else None
    notes, ext8 = [], False
    if cnt and bg > 1:
        notes.append(tx)
    if cnt:
        # BGxCNT traced: bit 7 gives the colour depth, bits 14-15 the size
        bpp, bpp_ok = (8 if cnt[0] & 0x80 else 4), True
        notes.append('BG%d CNT %#06x from %s' % (bg, cnt[0], cnt[1]))
        shape = bg_shape(len(e), cnt[0])
        if bpp == 8:
            off, on = trace.bg_ext_off(fn), trace.bg_ext_on(fn, region[3:])
            if off and not on:
                notes.append(off)
            elif on and not off:
                # 8bpp BG0/BG1 take extended slot bg, or bg + 2 with bit 13
                slot = bg + (2 if bg < 2 and cnt[0] & 0x2000 else 0)
                e8 = trace._lookup(trace.ext, fn, 'ext_bg_' + region[3:], icg)
                notes.append(on)
                if e8:
                    ext8, pal = True, e8[0][slot * 4096:(slot + 1) * 4096]
                    src_note = 'ext slot %d of %s' % (slot, e8[1])
                else:
                    bpp_ok = False
                    notes.append('no ext palette upload traced')
            else:
                bpp_ok = False
                notes.append('8bpp, but whether BG extended palettes are on is not proven')
    else:
        bpp, shape = 4, None
        bpp_ok = guess_bpp([e], tiles)[1].startswith('4bpp')
    fshape = trace.map_shape(m, len(e))
    shape = fshape or shape
    img, miss, size = render_map(mp, tiles, pal, bpp, shape, ext8, base)
    outside = Missing.outside
    if base:
        notes.append('tile set at char base +%#x' % base)
    # a 32-wide screen is row major whatever its height; a 64-wide map's
    # shape needs BGxCNT, and an inferred fragment width is only a guess
    layout_ok = shape is not None or (size.endswith('screen') and size.startswith('32x'))
    tier = 'verified' if miss == 0 and not outside and bpp_ok and layout_ok and pair_ok else 'unverified'
    od = os.path.join(out, tier, 'bg', os.path.dirname(m.lstrip('/')))
    os.makedirs(od, exist_ok=True)
    img.save(os.path.join(od, os.path.splitext(os.path.basename(m))[0] + '.png'))
    man.add(tier[:5], m.lstrip('/'), 'tiles=%s (%s), palette RAM %s of %s (%s, %dbpp)%s' % (
        os.path.basename(icg), pair, region, src_note, size, bpp,
        ''.join('; ' + n for n in notes) +
        ('' if not miss else ', %d px use colours never loaded' % miss) +
        ('' if not outside else ', %d cells use tiles outside this tile set (left blank)' % outside) +
        ('' if bpp_ok else ', depth not proven') +
        ('' if layout_ok else ', palette traced but map layout not proven')))
    return True

def dest_check(trace, m, fn, eng, bg, loads):
    """Do the traced copies of map m (MAP_COPIERS) all land on a BG that
    shows a char base the tile set was loaded to? loads: [(scene fn,
    engine, BG)] of every load of the tile set. The map is drawn for
    engine eng, so at least one copy must land there.
    -> (ok, note, BG the map is shown on). No traced copy: (True, None, bg)."""
    uses = trace.frag.get(m) or trace.frag.get(m.lower())
    if not uses:
        return True, None, bg
    notes, shown = set(), set()
    for w, mod, cf, d in uses:
        if d is None:
            return False, 'a copy in %s:%s goes to an untraced destination' % (mod, cf), bg
        n = None
        for lf, le, lb in loads:
            if le == d[0]:
                n = trace.same_chars(lf, le, lb, (mod, cf), int(d[1][2:]))
                if n:
                    break
        if not n:
            return False, 'copied to %s %s in %s:%s; no load of the tile set proven to share its char base' % (
                d[0], d[1], mod, cf), bg
        notes.add('copied to %s %s: %s' % (d[0], d[1], n))
        if d[0] == eng:
            shown.add(int(d[1][2:]))
    if not shown:
        return False, 'never copied to a %s BG' % eng, bg
    return True, '; '.join(sorted(notes)), shown.pop() if len(shown) == 1 else bg

def pair_by_char_base(out, man, trace, done):
    """Maps no tile-set load pairs with: every traced copy lands on a BG of
    one engine; the tile sets loaded (in the copy's module or arm9) to a BG
    proven to share that BG's char base are the candidates; the map is
    drawn when exactly one of them holds every tile it uses and no other
    candidate's tiles overlap those."""
    import gfxrefs
    loads = [(fn, region[3:], bg, base, icg) for icg, uses in trace.bg_uses().items()
             for fn, region, _, bg, base in uses]
    loads += [((m, c), e, int(b[2:]), o, p) for m, c, p, e, b, o in gfxrefs.char_copies(found=trace.refs)]
    for m, uses in sorted(trace.frag.items()):
        if m in done or not os.path.exists(trace.path(m)) or not uses:
            continue
        if any(d is None for _, _, _, d in uses) or len({d[0] for _, _, _, d in uses}) != 1:
            continue
        eng = uses[0][3][0]
        shown = {int(d[1][2:]) for _, _, _, d in uses}
        cmods = {mod for _, mod, _, _ in uses}
        # depth of the BG it is shown on (a text BG with a traced BGxCNT)
        cf = (uses[0][1], uses[0][2])
        cnts = set()
        for _, mod, c, d in uses:
            b = int(d[1][2:])
            cnt = trace.bgcnt((mod, c), eng, b) if trace.text_bg((mod, c), eng, b) else None
            cnts.add(cnt[0] & 0x80 if cnt else None)
        if cnts != {0}:
            continue                    # only proven 4bpp BGs for now
        tsz = 32
        e = struct.unpack('<%dH' % (os.path.getsize(trace.path(m)) // 2), open(trace.path(m), 'rb').read())
        used = {x & 0x3FF for x in e}
        cands = []
        for fn, le, lb, base, icg in loads:
            if le != eng or not (fn[0] in cmods or (fn[0] == 'arm9' and any(trace.reaches(fn, x) for x in cmods))):
                continue
            # a load inside a function that never returns cannot be in VRAM
            # while code outside it shows the map
            if gfxrefs.never_returns(*fn) and not any(c in gfxrefs.callee_closure(fn[1]) for _, _, c, _ in uses):
                continue
            notes = [trace.same_chars(fn, eng, lb, (mod, c), int(d[1][2:])) for _, mod, c, d in uses]
            if all(notes) and os.path.exists(trace.path(icg)):
                lo = base // tsz
                cands.append((fn, lb, base, icg, lo, lo + os.path.getsize(trace.path(icg)) // tsz, notes[0]))
        cover = [c for c in cands if all(c[4] <= t < c[5] for t in used)]
        if len({(c[3], c[2]) for c in cover}) != 1:
            continue
        c = cover[0]
        # other tile sets loaded to that char base whose tiles overlap the
        # ones it uses: which one is in VRAM when it is shown is not proven
        clash = sorted({'%s:%s %s' % (o[0][0], o[0][1], os.path.basename(o[3])) for o in cands
                        if (o[3], o[2]) != (c[3], c[2]) and any(o[4] <= t < o[5] for t in used)})
        fn, lb, base, icg = c[:4]
        region = 'bg_' + eng
        got = trace.palette_for(fn, region, icg)
        if got is None:
            continue
        pair = ('the only tile set loaded to that char base holding all of tiles %d-%d (loaded by %s:%s); copied to %s BG%s: %s'
                % (min(used), max(used), fn[0], fn[1], eng, '/'.join(map(str, sorted(shown))), c[6]))
        bshow = shown.pop() if len(shown) == 1 else lb
        if clash:
            pair += '; also loaded there with overlapping tiles: ' + ', '.join(clash)
        if draw_traced_map(out, man, trace, m, icg, open(trace.path(icg), 'rb').read(), fn, region, bshow,
                           got, not clash, pair, base):
            done.add(m)

def do_bg(src, out, man, trace):
    done = set()
    for icg, uses in sorted(trace.bg_uses().items()):
        gp = trace.path(icg)
        if not os.path.exists(gp):
            continue
        tiles = open(gp, 'rb').read()
        for fn, region, maps, bg, base in uses:
            got = trace.palette_for(fn, region, icg)
            if got is None:
                continue
            fn_icgs = sorted({r[5] for r in trace.byfn[fn] if r[5].endswith('.icg')})
            for m in maps:
                if m in done or best_match(m, fn_icgs) != icg:
                    continue
                # the map is loaded to the heap and copied to VRAM later, so
                # its tile set is the one its function loads; with several,
                # only a file name that extends the tile set's name decides it
                if len(fn_icgs) == 1:
                    pair_ok, pair = True, 'only tile set the function loads'
                else:
                    pair_ok = stem(m).startswith(stem(icg))
                    pair = 'name match among %d tile sets%s' % (len(fn_icgs), '' if pair_ok else ' (weak)')
                ok, note, shown = dest_check(trace, m, fn, region[3:], bg,
                                             [(f, r[3:], b) for f, r, _, b, _ in uses])
                if note:
                    pair += '; ' + note
                pair_ok = pair_ok and ok
                if draw_traced_map(out, man, trace, m, icg, tiles, fn, region, shown, got, pair_ok, pair, base):
                    done.add(m)
    pair_by_char_base(out, man, trace, done)
    for m, icg, fn, region, bg in bg_scene_rules(trace):
        if m in done or not os.path.exists(trace.path(icg)):
            continue
        got = trace.palette_for(fn, region, icg)
        if got and draw_traced_map(out, man, trace, m, icg, open(trace.path(icg), 'rb').read(), fn, region, bg,
                                   got, True, 'rule bg-scene (config/asset_rules.txt)'):
            done.add(m)
    # everything else: guessed from file names
    for d in sorted({os.path.dirname(p) for p in glob.glob(os.path.join(src, '**', '*.icg'), recursive=True)}):
        icgs = sorted(glob.glob(os.path.join(d, '*.icg')))
        icls = sorted(glob.glob(os.path.join(d, '*.icl')))
        rel = os.path.relpath(d, src)
        od = os.path.join(out, 'unverified', 'bg', rel)
        os.makedirs(od, exist_ok=True)
        for g in icgs:
            tiles = open(g, 'rb').read()
            tile_sheet(tiles, GREY16, 4).save(os.path.join(out, 'unverified', 'bg', rel,
                                                         os.path.splitext(os.path.basename(g))[0] + '.tiles.png'))
        for m in sorted(glob.glob(os.path.join(d, '*.isc'))):
            r = os.path.relpath(m, src)
            if '/' + r in done:
                continue
            g = best_match(m, icgs)
            if not g:
                man.add('skip', r, 'no traced load and no .icg here with a matching name')
                continue
            lp = best_match(m, icls)
            pal = read_palette(open(lp, 'rb').read()) if lp else GREY256
            n = os.path.getsize(m) // 2
            img, miss, size = render_map(m, open(g, 'rb').read(), pal, 4, trace.map_shape('/' + r, n))
            img.save(os.path.join(od, os.path.splitext(os.path.basename(m))[0] + '.png'))
            man.add('guess', r, 'tiles=%s palette=%s (file names only) %s' % (
                os.path.basename(g), os.path.basename(lp) if lp else 'none', size))

# ---------------------------------------------------------------- metasprites

OBJ_SIZE = {(0, 0): (8, 8), (0, 1): (16, 16), (0, 2): (32, 32), (0, 3): (64, 64),
            (1, 0): (16, 8), (1, 1): (32, 8), (1, 2): (32, 16), (1, 3): (64, 32),
            (2, 0): (8, 16), (2, 1): (8, 32), (2, 2): (16, 32), (2, 3): (32, 64)}

def kn_blocks(d):
    """KnCE: magic, then size-prefixed blocks (animations, cells, [tiles])."""
    out, o = [], 4
    while o + 4 <= len(d):
        n = struct.unpack_from('<I', d, o)[0]
        if n < 4 or o + n > len(d):
            break
        out.append((o, n))
        o += n
    return out

def kn_table(d, b):
    first = struct.unpack_from('<H', d, b + 4)[0]
    return [b + struct.unpack_from('<H', d, b + 4 + 2 * i)[0] for i in range((first - 4) // 2)]

def kn_cells(d, bl):
    if len(bl) < 2 or bl[1][1] <= 4:
        return []
    res = []
    for c in kn_table(d, bl[1][0]):
        k = struct.unpack_from('<H', d, c)[0]
        res.append([struct.unpack_from('<3H', d, c + 2 + 6 * j) for j in range(k)])
    return res

def kn_anims(d, bl):
    if not bl or bl[0][1] <= 4:
        return []
    res = []
    for a in kn_table(d, bl[0][0]):
        mode, loop, n = d[a], d[a + 1], struct.unpack_from('<H', d, a + 2)[0]
        res.append((mode, loop, [struct.unpack_from('<2H', d, a + 4 + 4 * i) for i in range(n)]))
    return res

def kn_tiles(path, d, bl):
    """Tile data: the KnCE's own third block, else the matching .knch."""
    if len(bl) > 2 and bl[2][1] > 8:
        o = bl[2][0]
        hs, n = struct.unpack_from('<HH', d, o + 4)
        return d[o + 4 + hs - 4:o + 4 + hs - 4 + n], 'embedded'
    ch = path[:-1] + 'h'
    if os.path.exists(ch):
        c = open(ch, 'rb').read()
        hs, n = struct.unpack_from('<HH', c, 8)
        return c[4 + hs:4 + hs + n], os.path.basename(ch)
    return None, None

def oam_end(cells, unit):
    mx = 0
    for c in cells:
        for a0, a1, a2 in c:
            w, h = OBJ_SIZE.get((a0 >> 14, a1 >> 14), (8, 8))
            mx = max(mx, (a2 & 0x3FF) * unit + w * h * (8 if a0 & 0x2000 else 4) // 8)
    return mx

def tile_unit(cells, n):
    """Bytes per OAM tile number: the unit whose tiles end exactly at the
    end of the data, else the largest that fits (see graphics.md)."""
    fits = [u for u in (32, 64, 128, 256) if oam_end(cells, u) <= n]
    exact = [u for u in fits if oam_end(cells, u) == n]
    return (exact or fits or [32])[-1]

def unit_evidence(path, cells, n, unit, embedded=False):
    """Why the tile unit can be trusted, or None. For a .knch the unit is
    32 << the OBJ mapping mode in DISPCNT when the sprite is drawn
    (ObjVram_GetTileShift), which is not traced per scene yet. Embedded tiles are
    copied to VRAM by the OAM builder, which reads them in 32-byte units."""
    if embedded:
        return 'embedded tiles: Sprite_WriteOam reads them in 32-byte units' if unit == 32 else None
    if not any(a2 & 0x3FF for c in cells for _, _, a2 in c):
        return 'only tile 0 used'
    m = re.match(r'v(\d+)_', os.path.basename(path))
    if m and int(m.group(1)) == unit:
        return 'matches the v%d_ file name' % unit
    if oam_end(cells, unit) == n:
        return 'cells end exactly at the end of the tile data'
    return None

def draw_cell(cell, tiles, unit, pal):
    parts = []
    for a0, a1, a2 in cell:
        w, h = OBJ_SIZE.get((a0 >> 14, a1 >> 14), (8, 8))
        y = a0 & 0xFF; y -= 256 if y >= 128 else 0
        x = a1 & 0x1FF; x -= 512 if x >= 256 else 0
        parts.append((x, y, w, h, a0, a1, a2))
    if not parts:
        return None, (0, 0)
    x0 = min(p[0] for p in parts); y0 = min(p[1] for p in parts)
    x1 = max(p[0] + p[2] for p in parts); y1 = max(p[1] + p[3] for p in parts)
    img = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
    px = img.load()
    for x, y, w, h, a0, a1, a2 in reversed(parts):          # entry 0 is on top
        bpp = 8 if a0 & 0x2000 else 4
        tsz = 8 * bpp
        affine = a0 & 0x100
        hf = not affine and a1 & 0x1000
        vf = not affine and a1 & 0x2000
        base = (a2 & 0x3FF) * unit
        pb = (a2 >> 12) * 16 if bpp == 4 else 0
        cpal = pal
        if bpp == 8 and isinstance(pal, Pal):
            # traced palette: 8bpp OBJ take ext palette slot attr2>>12 when
            # the scene uploads ext palettes; otherwise it cannot be told
            # whether ext-palette mode is on, so the colours are unproven
            if pal.ext is not None:
                cpal, pb = pal.ext, (a2 >> 12) * 256
            else:
                Missing.ext += 1
        for ty in range(h // 8):
            for tx in range(w // 8):
                pix = tile_pixels(tiles, base + (ty * (w // 8) + tx) * tsz, bpp)
                for k, v in enumerate(pix):
                    if not v:
                        continue
                    sx, sy = tx * 8 + k % 8, ty * 8 + k // 8
                    if hf: sx = w - 1 - sx
                    if vf: sy = h - 1 - sy
                    px[x - x0 + sx, y - y0 + sy] = colour(cpal, pb + v) + (255,)
    return img, (x0, y0)

def write_sprite(od, cells, anims, tiles, unit, pal):
    """Draw every cell and animation; returns pixels drawn with unloaded colours."""
    os.makedirs(od, exist_ok=True)
    Missing.n = 0
    imgs = []
    for i, c in enumerate(cells):
        img, org = draw_cell(c, tiles, unit, pal)
        imgs.append((img, org))
        if img is not None:
            img.save(os.path.join(od, 'cell_%03d.png' % i))
    miss = Missing.n
    for i, (mode, loop, frames) in enumerate(anims):
        fr = [(imgs[c] if c < len(imgs) else (None, (0, 0)), dur) for dur, c in frames]
        fr = [(im, org, dur) for (im, org), dur in fr if im is not None]
        if not fr:
            continue
        x0 = min(o[0] for _, o, _ in fr); y0 = min(o[1] for _, o, _ in fr)
        x1 = max(o[0] + im.width for im, o, _ in fr); y1 = max(o[1] + im.height for im, o, _ in fr)
        seq = []
        for im, o, _ in fr:
            f = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
            f.paste(im, (o[0] - x0, o[1] - y0))
            seq.append(f)
        seq[0].save(os.path.join(od, 'anim_%02d.gif' % i), save_all=True, append_images=seq[1:],
                    duration=[max(20, round(dur * 1000 / 60)) for _, _, dur in fr],
                    loop=0 if mode == 1 else 1, disposal=2)
    return miss

def load_rules(root):
    """config/asset_rules.txt -> (anim-palette rules, obj-scene rules)."""
    rules, scenes = {}, collections.defaultdict(list)
    fixed = {}
    p = os.path.join(root, 'config', 'asset_rules.txt')
    for line in open(p, encoding='utf-8') if os.path.exists(p) else []:
        f = line.split('#')[0].split()
        if len(f) == 5 and f[0] == 'anim-palette':
            lo, hi = (int(x) for x in f[4].split('-'))
            rules[f[1]] = (f[2], int(f[3], 0), range(lo, hi + 1))
        elif len(f) == 5 and f[0] == 'obj-palette':
            fixed[f[1].lower()] = (int(f[2]), f[3], [int(x, 0) for x in f[4].split(',')])
        elif len(f) == 4 and f[0] == 'obj-scene' and f[3] in ('main', 'sub'):
            mod, fn = f[2].split(':')
            # a printf-style path (the code builds it with sprintf) names
            # every file it can produce
            if "%" in f[1]:
                import gfxrefs
                rx = gfxrefs.fmt_regex(f[1])
                paths = [x for x in gfxrefs.all_files() if rx.match(x)]
            else:
                paths = [f[1]]
            for x in paths:
                scenes[x.lower()].append(((mod, fn), 'obj_' + f[3], 'rule obj-scene (config/asset_rules.txt)'))
    return rules, scenes, fixed

def do_obj(src, out, man, trace):
    uses = trace.obj_uses()
    rules, scenes, fixed = load_rules(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for path in sorted(glob.glob(os.path.join(src, '**', '*.knce'), recursive=True)):
        rel = os.path.relpath(path, src)
        d = open(path, 'rb').read()
        if d[:4] != b'KnCE':
            man.add('skip', rel, 'no KnCE magic')
            continue
        bl = kn_blocks(d)
        cells, anims = kn_cells(d, bl), kn_anims(d, bl)
        tiles, tsrc = kn_tiles(path, d, bl)
        if tiles is None:
            man.add('skip', rel, '%d cells, no tile data (no .knch, none embedded)' % len(cells))
            continue
        # where the tiles go: a .knch is keyed by its own path; embedded tiles
        # by the .knce (see CodeTrace.obj_uses), plus obj-scene rules
        key = ('/' + rel if tsrc == 'embedded' else '/' + rel[:-1] + 'h').lower()
        my_uses = uses.get(key, []) + scenes.get(('/' + rel).lower(), [])
        unit = 32 if tsrc == 'embedded' else tile_unit(cells, len(tiles))
        uev = unit_evidence(path, cells, len(tiles), unit, tsrc == 'embedded')
        info = '%d cells, %d anims; tiles=%s unit=%d (%s)' % (len(cells), len(anims), tsrc, unit,
                                                              uev or 'largest unit that fits; unproven')
        # 0a. obj-palette rule: the code loads icl[off:+0x20] into the one
        # slot the cells select; one variant per offset the code can pick
        if ('/' + rel).lower() in fixed:
            slot, icl, offs = fixed[('/' + rel).lower()]
            raw = open(trace.path(icl), 'rb').read()
            miss, eight = 0, any(a0 >> 13 & 1 for cell in cells for a0, _, _ in cell)
            od = os.path.join(out, 'verified', 'obj', os.path.splitext(rel)[0])
            for off in offs:
                pal = [None] * 256
                pal[slot * 16:slot * 16 + 16] = (read_palette(raw[off:off + 32]) + [None] * 16)[:16]
                d = od if len(offs) == 1 else os.path.join(od, 'pal_%#04x' % off)
                miss += write_sprite(d, cells, anims, tiles, unit, pal)
            ok = not miss and uev and not eight
            if not ok:
                ud = os.path.join(out, 'unverified', 'obj', os.path.splitext(rel)[0])
                os.makedirs(os.path.dirname(ud), exist_ok=True)
                os.replace(od, ud)
            man.add('verif' if ok else 'unver', rel, '%s; rule obj-palette: palette %d = %s[%s +0x20] (config/asset_rules.txt)%s' % (
                info, slot, os.path.basename(icl), '|'.join('%#x' % o for o in offs),
                '' if not miss else ', %d px use colours never loaded' % miss))
            continue
        # 0. a rule in config/asset_rules.txt
        if '/' + rel in rules:
            icl, stride, span = rules['/' + rel]
            raw = open(trace.path(icl), 'rb').read()
            od = os.path.join(out, 'verified', 'obj', os.path.splitext(rel)[0])
            miss = 0
            for i, (mode, loop, frames) in enumerate(anims):
                if i in span:
                    pal = read_palette(raw[i * stride:i * stride + 32])
                    pal = (pal + [None] * 16)[:16] + [None] * 240
                else:
                    got = None
                    for fn, region, _ in my_uses:
                        got = got or trace.palette_for(fn, region, '/' + rel)
                    pal = got[0] if got else [None] * 256
                pal = (pal + [None] * 16)[:16] + [None] * 240
                used = sorted({c for _, c in frames if c < len(cells)})
                sub = [cells[c] if c in used else [] for c in range(len(cells))]
                miss += write_sprite(os.path.join(od, 'anim_%02d' % i), sub, [(mode, loop, frames)], tiles, unit, pal)
            if miss or not uev:
                ud = os.path.join(out, 'unverified', 'obj', os.path.splitext(rel)[0])
                os.makedirs(os.path.dirname(ud), exist_ok=True)
                os.replace(od, ud)
            man.add('verif' if not miss and uev else 'unver', rel, '%s; rule: animations %d-%d use %s[N*%#x], others traced palette RAM (config/asset_rules.txt)%s' % (
                info, span[0], span[-1], os.path.basename(icl), stride, '' if not miss else ', %d px use colours never loaded' % miss))
            continue
        # 1. palette RAM of the function that loads this sprite's tiles
        best = None
        for fn, region, how in my_uses:
            got = trace.palette_for(fn, region, '/' + rel)
            if got is None:
                continue
            pal, src_note = got
            if how != 'constant path':
                src_note += ' [%s]' % how
            Missing.n = Missing.ext = 0
            for c in cells:
                draw_cell(c, tiles, unit, pal)
            score = (Missing.n + Missing.ext, Missing.ext, Missing.n)
            if best is None or score < best[0]:
                best = (score, src_note, region, pal)
            if score[0] == 0:
                break
        if best is not None:
            (_, ext8, miss), fn, region, pal = best
            tier = 'verified' if miss == 0 and ext8 == 0 and uev else 'unverified'
            write_sprite(os.path.join(out, tier, 'obj', os.path.splitext(rel)[0]), cells, anims, tiles, unit, pal)
            why = []
            if miss:
                why.append('%d px use colours never loaded' % miss)
            if ext8:
                why.append('8bpp parts drawn with normal palette RAM; no ext palette upload traced, so ext-palette mode is unknown')
            if not uev:
                why.append('tile unit unproven')
            man.add(tier[:5], rel, '%s; palette RAM %s of %s%s' % (info, region, fn,
                    ''.join(', ' + w for w in why)))
            continue
        # 2. no traced palette: guess from file names
        icls = sorted(glob.glob(os.path.join(os.path.dirname(path), '*.icl')))
        lp = best_match(path, icls)
        eight = any(a0 & 0x2000 for c in cells for a0, _, _ in c)
        pal = read_palette(open(lp, 'rb').read()) if lp else (GREY256 if eight else GREY16 * 16)
        write_sprite(os.path.join(out, 'unverified', 'obj', os.path.splitext(rel)[0]), cells, anims, tiles, unit, pal)
        why = 'tiles loaded by traced code, but no palette load beside it' if my_uses \
            else 'not loaded through a constant path in the code'
        man.add('guess', rel, '%s; palette=%s (file names only; %s)' % (
            info, os.path.basename(lp) if lp else 'none (grey)', why))

# ---------------------------------------------------------------- containers

def split_offsets(d):
    """u32 n, u32 offsets[n]; entry i is [offsets[i], offsets[i+1]), so there
    are n - 1 entries and offsets[n-1] is the end of the data. This is how
    PackFile_SeekEntry reads entry i: the u32s at file offsets 4 + 4*i and
    4 + 4*(i+1), seek to the first, size = their difference. The first entry
    may start after zero padding (the chara/ files pad to 0x20)."""
    if len(d) < 8:
        return None
    n = struct.unpack_from('<I', d, 0)[0]
    if not (1 < n < 4096) or 4 + 4 * n > len(d):
        return None
    offs = list(struct.unpack_from('<%dI' % n, d, 4))
    if offs[0] < 4 + 4 * n or d[4 + 4 * n:offs[0]].strip(b'\0') or \
            offs != sorted(offs) or offs[-1] != len(d):
        return None
    return [d[a:b] for a, b in zip(offs, offs[1:])]

# Nitro 3D file magics -> the usual extensions
NITRO_EXT = {b'BMD0': '.nsbmd', b'BCA0': '.nsbca', b'BTX0': '.nsbtx', b'BTP0': '.nsbtp',
             b'BTA0': '.nsbta', b'BMA0': '.nsbma', b'BVA0': '.nsbva'}

# .bin files the code reads with PackFile_LoadEntry (same layout as .arc), and
# the function that reads each one.
PACK_BINS = {
    'Avatar/avabody.bin': 'Avatar_LoadBody', 'Avatar/avahead.bin': 'Avatar_LoadHead',
    'Avatar/avaface.bin': 'Chara_LoadFace', 'Avatar/avaitem.bin': 'Avatar_LoadExtraPart',
    'Avatar/avaother.bin': 'Avatar_LoadExtraPart', 'Effect/eff_data.bin': 'ModelVram_LoadEffEntryRaw',
    'map/map_data.bin': 'BoardMapObj_LoadMapDataEntry', 'sys/ava_icon/ava_icon.bin': 'AvaIcon_LoadEntry',
    'sys/msg_win.bin': 'ModelVram_LoadModelEntry (Mode14Obj_PrintTalkMsg, BoardCmd_OpenTextBox)',
}

def do_arc(src, out, man):
    paths = sorted(glob.glob(os.path.join(src, '**', '*.arc'), recursive=True) +
                   glob.glob(os.path.join(src, '**', '*.ca'), recursive=True) +
                   [os.path.join(src, p) for p in PACK_BINS if os.path.exists(os.path.join(src, p))])
    for path in paths:
        rel = os.path.relpath(path, src)
        d = open(path, 'rb').read()
        comp = ''
        if path.endswith('.ca'):
            try:
                d = ndscomp.decompress(d); comp = 'decompressed, '
            except Exception as e:  # noqa: BLE001
                man.add('skip', rel, 'decompression failed: %s' % e)
                continue
        parts = split_offsets(d)
        od = os.path.join(out, 'arc', rel)
        os.makedirs(od, exist_ok=True)
        if parts is None:
            open(os.path.join(od, 'data.bin'), 'wb').write(d)
            man.add('arc', rel, comp + 'not an offset table; written whole')
            continue
        kinds = []
        for i, p in enumerate(parts):
            ext = NITRO_EXT.get(p[:4], '.bin') if p else '.empty'
            kinds.append(ext[1:])
            open(os.path.join(od, '%03d%s' % (i, ext)), 'wb').write(p)
        summary = ', '.join('%d %s' % (kinds.count(k), k) for k in sorted(set(kinds)))
        reader = PACK_BINS.get(rel.replace(os.sep, '/'))
        man.add('arc', rel, comp + '%d entries: %s%s' % (len(parts), summary,
                '; read by ' + reader if reader else ''))

# ---------------------------------------------------------------- 3D textures

def nitro_dict(d, o):
    """[(name, entry bytes)] of a Nitro resource dictionary at o."""
    num = d[o + 1]
    p = o + struct.unpack_from('<H', d, o + 6)[0]        # tree size -> data section
    es = struct.unpack_from('<H', d, p)[0]
    ents = [d[p + 4 + i * es: p + 4 + (i + 1) * es] for i in range(num)]
    names = p + 4 + num * es
    return [(d[names + 16 * i: names + 16 * i + 16].split(b'\0')[0].decode('latin1'), e)
            for i, e in enumerate(ents)]

def nitro_blocks(d):
    return {d[b:b + 4]: b for b in (struct.unpack_from('<I', d, 0x10 + 4 * i)[0]
                                    for i in range(struct.unpack_from('<H', d, 0xE)[0]))}

def mdl_pairs(d, b):
    """texture name -> set of palette names that share a material (MDL0 of one file)."""
    out = {}
    for _, e in nitro_dict(d, b + 8):
        mo = b + struct.unpack_from('<I', e, 0)[0]
        ma = mo + struct.unpack_from('<I', d, mo + 8)[0]
        to, po = struct.unpack_from('<HH', d, ma)
        mats = [n for n, _ in nitro_dict(d, ma + 4)]
        def by_mat(o):
            r = collections.defaultdict(set)
            for n, e2 in nitro_dict(d, ma + o):
                off, cnt = struct.unpack_from('<HB', e2, 0)
                for i in range(cnt):
                    r[mats[d[ma + off + i]]].add(n)
            return r
        tm, pm = by_mat(to), by_mat(po)
        for m, texs in tm.items():
            for t in texs:
                out.setdefault(t, set()).update(pm.get(m, ()))
    return out

def bgr555(c):
    return ((c & 31) * 255 // 31, ((c >> 5) & 31) * 255 // 31, ((c >> 10) & 31) * 255 // 31)

def draw_texture(d, fmt, w, h, tex, cmp_idx, pal):
    """GX texture -> RGBA image. pal(i) gives colour i (None: grey index)."""
    im = Image.new('RGBA', (w, h)); px = im.load()
    ncol = {1: 32, 2: 4, 3: 16, 4: 256, 6: 8}.get(fmt, 0)
    def col(i):
        c = pal(i) if pal else None
        return c if c else (i * 255 // max(1, ncol - 1),) * 3
    if fmt == 5:                        # 4x4 compressed
        for by in range(h // 4):
            for bx in range(w // 4):
                k = by * (w // 4) + bx
                blk = struct.unpack_from('<I', d, tex + 4 * k)[0]
                pi = struct.unpack_from('<H', d, cmp_idx + 2 * k)[0]
                base, mode = (pi & 0x3FFF) * 2, pi >> 14
                cs = [col(base + j) + (255,) for j in range(4)]
                if mode in (0, 1): cs[3] = (0, 0, 0, 0)
                if mode == 1: cs[2] = tuple((a + b) // 2 for a, b in zip(cs[0][:3], cs[1][:3])) + (255,)
                if mode == 3:
                    cs[2] = tuple((5 * a + 3 * b) // 8 for a, b in zip(cs[0][:3], cs[1][:3])) + (255,)
                    cs[3] = tuple((3 * a + 5 * b) // 8 for a, b in zip(cs[0][:3], cs[1][:3])) + (255,)
                for yy in range(4):
                    for xx in range(4):
                        px[bx * 4 + xx, by * 4 + yy] = cs[(blk >> (2 * (yy * 4 + xx))) & 3]
        return im
    bpp = {1: 8, 2: 2, 3: 4, 4: 8, 6: 8, 7: 16}[fmt]
    for i in range(w * h):
        if bpp == 16:
            c = struct.unpack_from('<H', d, tex + 2 * i)[0]
            px[i % w, i // w] = bgr555(c) + (255 if c & 0x8000 else 0,)
            continue
        v = (d[tex + i * bpp // 8] >> ((i * bpp) % 8)) & ((1 << bpp) - 1)
        if fmt == 1: px[i % w, i // w] = col(v & 31) + ((v >> 5) * 255 // 7,)
        elif fmt == 6: px[i % w, i // w] = col(v & 7) + ((v >> 3) * 255 // 31,)
        else: px[i % w, i // w] = col(v) + (255,)
    return im

def tex0_textures(d, pairs):
    """Yield (name, image, tier, note) for every texture of the TEX0 block."""
    t = nitro_blocks(d)[b'TEX0']
    tex_base = t + struct.unpack_from('<I', d, t + 0x14)[0]
    cmp_base = t + struct.unpack_from('<I', d, t + 0x24)[0]
    idx_base = t + struct.unpack_from('<I', d, t + 0x28)[0]
    pal_base = t + struct.unpack_from('<I', d, t + 0x38)[0]
    pals = {n: struct.unpack_from('<H', e, 0)[0] << 3
            for n, e in nitro_dict(d, t + struct.unpack_from('<I', d, t + 0x34)[0])}
    for name, e in nitro_dict(d, t + struct.unpack_from('<H', d, t + 0x0E)[0]):
        prm = struct.unpack_from('<I', e, 0)[0]
        off, fmt = (prm & 0xFFFF) << 3, (prm >> 26) & 7
        w, h = 8 << ((prm >> 20) & 7), 8 << ((prm >> 23) & 7)
        if fmt == 0:
            continue
        mat = pairs.get(name, set()) & set(pals)
        if len(mat) == 1:
            pn, tier, note = mat.pop(), 'verif', 'palette %s from the model\'s material'
        elif fmt == 7:
            pn, tier, note = None, 'verif', 'direct colour%s'
        elif name + '_pl' in pals:
            pn, tier, note = name + '_pl', 'guess', 'palette %s by name only'
        elif len(pals) == 1:
            pn, tier, note = next(iter(pals)), 'guess', 'palette %s: the only one in the file'
        else:
            pn, tier, note = None, 'guess', 'no palette paired%s: grey indices'
        def pal(i, pn=pn):
            a = pal_base + pals[pn] + 2 * i
            return bgr555(struct.unpack_from('<H', d, a)[0]) if a + 2 <= len(d) else None
        tex = (cmp_base if fmt == 5 else tex_base) + off
        im = draw_texture(d, fmt, w, h, tex, idx_base + off // 2, pal if pn else None)
        yield name, im, tier, '%dx%d format %d, ' % (w, h, fmt) + (note % (pn or ''))

def do_tex(src, out, man):
    """Textures of every Nitro model / texture file, loose or inside a container,
    and the board-square textures masu/*.tximg (paired with the .txplt files
    MasuTex_Load loads; drawn with the first 16 colours of each)."""
    items = []
    for path in sorted(glob.glob(os.path.join(src, '**', '*.nsb*'), recursive=True)):
        items.append((os.path.relpath(path, src), open(path, 'rb').read()))
    for path in sorted(glob.glob(os.path.join(src, '**', '*.arc'), recursive=True) +
                       glob.glob(os.path.join(src, '**', '*.ca'), recursive=True) +
                       [os.path.join(src, p) for p in PACK_BINS if os.path.exists(os.path.join(src, p))]):
        d = open(path, 'rb').read()
        if path.endswith('.ca'):
            try:
                d = ndscomp.decompress(d)
            except Exception:  # noqa: BLE001
                continue
        for i, p in enumerate(split_offsets(d) or []):
            if p[:4] in (b'BMD0', b'BTX0'):
                items.append((os.path.join(os.path.relpath(path, src), '%03d%s' % (i, NITRO_EXT[p[:4]])), p))
    for rel, d in items:
        if d[:4] not in (b'BMD0', b'BTX0'):
            continue
        try:
            blocks = nitro_blocks(d)
            if b'TEX0' not in blocks:
                continue
            pairs = mdl_pairs(d, blocks[b'MDL0']) if b'MDL0' in blocks else {}
            for name, im, tier, note in tex0_textures(d, pairs):
                od = os.path.join(out, 'verified' if tier == 'verif' else 'unverified', 'tex', rel)
                os.makedirs(od, exist_ok=True)
                im.save(os.path.join(od, name + '.png'))
                man.add(tier, rel + ':' + name, note)
        except (struct.error, IndexError, KeyError) as e:
            man.add('skip', rel, 'texture data not understood: %s' % e)
    masu = os.path.join(src, 'masu')
    for img, pals in (('masu', ('masu', 'masu_ue', 'mise')), ('4_col_suji', ('4_col_suji',))):
        p = os.path.join(masu, img + '.tximg')
        if not os.path.exists(p):
            continue
        d = open(p, 'rb').read()                    # bytes 0-2: format, size shifts (Tximg_LoadToVram)
        fmt, w, h = d[0], 8 << d[1], 8 << d[2]
        for pn in pals:
            pd = open(os.path.join(masu, pn + '.txplt'), 'rb').read()
            cols = [bgr555(c) for c in struct.unpack_from('<%dH' % (struct.unpack_from('<I', pd, 0)[0] // 2), pd, 4)]
            im = draw_texture(d, fmt, w, h, 8, 0, lambda i: cols[i] if i < len(cols) else None)
            od = os.path.join(out, 'unverified', 'tex', 'masu')
            os.makedirs(od, exist_ok=True)
            im.save(os.path.join(od, '%s.%s.png' % (img, pn)))
            man.add('guess', 'masu/%s.tximg' % img, '%dx%d format %d, palette %s.txplt colours 0-15 (which '
                    'part of the palette each square uses is not traced)' % (w, h, fmt, pn))

# ---------------------------------------------------------------- fonts

def do_font(src, out, man):
    import font
    arm9 = open(os.path.join(src, 'arm9.bin'), 'rb').read()
    od = os.path.join(out, 'font')
    os.makedirs(od, exist_ok=True)
    font.sheet(font.glyphs(arm9)).save(os.path.join(od, 'font10x10.png'))
    widths = arm9[0x020B75B0 - 0x02000000:0x020B75B0 - 0x02000000 + 743]
    base = 0x020C8A10 - 0x02000000
    shade = [(255, 255, 255), (40, 40, 40), (140, 140, 140), (235, 235, 255)]
    cols, s = 32, 3
    img = Image.new('RGB', (cols * 12 * s, ((743 + cols - 1) // cols) * 14 * s), (255, 200, 255))
    px = img.load()
    for g in range(743):
        w = widths[g]
        bits = [(b >> sh) & 3 for b in arm9[base + 30 * g:base + 30 * g + 30] for sh in (6, 4, 2, 0)]
        ox, oy = (g % cols) * 12 * s, (g // cols) * 14 * s
        for y in range(12):
            for x in range(w):
                for dy in range(s):
                    for dx in range(s):
                        px[ox + x * s + dx, oy + y * s + dy] = shade[bits[y * w + x]]
    img.save(os.path.join(od, 'font12_variable.png'))
    man.add('font', 'arm9.bin', 'font10x10.png (0x020C4180), font12_variable.png (0x020C8A10, widths 0x020B75B0)')

# ---------------------------------------------------------------- chance cards

CARD_SIZE, CARD_PAL, CARD_CHR = 0xEB8, 0x60, 0xD80

def draw_card(rec):
    """One sys/chancecard.bin record as ColleChanceCard_LoadCard /
    ColleChanceCard_LoadCardBg use it: 0x60 bytes to sub BG palette 0x1A0
    (colours 208-255), 0xD80 bytes of 4bpp characters to BG1 char 0x7280
    (= character 0x394), then 9 rows of 12 u16 screen entries, each added to
    0x394 - 0x14 * row. The image is the 12 x 9 cells those entries name."""
    pal = Pal([None] * 256)
    for j in range(CARD_PAL // 2):
        pal[208 + j] = Image_rgb(rec[2 * j] | rec[2 * j + 1] << 8)
    chars = rec[CARD_PAL:CARD_PAL + CARD_CHR]
    ents = []
    for row in range(9):
        for col in range(12):
            e = struct.unpack_from('<H', rec, CARD_PAL + CARD_CHR + 2 * (12 * row + col))[0]
            t = (e & 0x3FF) + 0x394 - 0x14 * row - 0x394     # character within this record
            ents.append((e & ~0x3FF) | (t & 0x3FF) if t >= 0 else 0x3FF)
    Missing.n = Missing.outside = 0
    img = draw_map(ents, 12, 9, chars, pal, 4)
    return img, Missing.n, Missing.outside

def Image_rgb(v):
    r, g, b = v & 31, (v >> 5) & 31, (v >> 10) & 31
    return (r << 3 | r >> 2, g << 3 | g >> 2, b << 3 | b >> 2)

def do_cards(src, out, man):
    p = os.path.join(src, 'sys', 'chancecard.bin')
    if not os.path.exists(p):
        return
    d = open(p, 'rb').read()
    n = len(d) // CARD_SIZE
    od = os.path.join(out, 'verified', 'chancecard')
    os.makedirs(od, exist_ok=True)
    bad = []
    for i in range(n):
        img, miss, outside = draw_card(d[i * CARD_SIZE:(i + 1) * CARD_SIZE])
        if miss or outside:
            bad.append(i)
        img.save(os.path.join(od, 'card_%03d.png' % i))
    man.add('verif' if not bad else 'unver', 'sys/chancecard.bin',
            '%d cards of %#x bytes (ColleChanceCard_LoadCard seeks n * %#x): palette, characters and '
            'screen as ColleChanceCard_LoadCardBg / _LoadCard load them%s' % (
                n, CARD_SIZE, CARD_SIZE, '' if not bad else '; cards %s use cells outside the record' % bad))
    # files.narc holds a different, single-record sys/chancecard.bin; no code
    # opens files.narc, so it is drawn with the same layout but not verified
    q = os.path.join(src, 'files.narc')
    if os.path.exists(q):
        import narc
        for name, data in narc.parse(open(q, 'rb').read()):
            if name == 'sys/chancecard.bin' and len(data) % CARD_SIZE == 0 and data != d[:len(data)]:
                ud = os.path.join(out, 'unverified', 'chancecard')
                os.makedirs(ud, exist_ok=True)
                for i in range(len(data) // CARD_SIZE):
                    img, miss, outside = draw_card(data[i * CARD_SIZE:(i + 1) * CARD_SIZE])
                    img.save(os.path.join(ud, 'files_narc_card_%03d.png' % i))
                man.add('unver', 'files.narc:sys/chancecard.bin',
                        '%d card(s), matching none of sys/chancecard.bin; drawn with its layout, '
                        'but no code opens files.narc' % (len(data) // CARD_SIZE))

# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('extract'); ap.add_argument('out')
    ap.add_argument('--only', default='bg,obj,arc,font,cards,tex')
    a = ap.parse_args()
    src = os.path.join(a.extract, 'files')
    man = Manifest()
    parts = a.only.split(',')
    trace = CodeTrace(src) if 'bg' in parts or 'obj' in parts else None
    for part in parts:
        if part == 'font':
            do_font(a.extract, a.out, man)
        elif part == 'arc':
            do_arc(src, a.out, man)
        elif part == 'cards':
            do_cards(src, a.out, man)
        elif part == 'tex':
            do_tex(src, a.out, man)
        else:
            {'bg': do_bg, 'obj': do_obj}[part](src, a.out, man, trace)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, 'manifest.txt'), 'w', encoding='utf-8') as f:
        f.write('# Generated by tools/assets.py from your own ROM. Do not commit.\n')
        f.write('# verif = palette from the code, all colours loaded; unver = palette from the code\n')
        f.write('# but some colours never loaded (magenta); guess = palette from file names only.\n')
        f.write('\n'.join(man.lines) + '\n')
    kinds = {}
    for l in man.lines:
        kinds[l.split()[0]] = kinds.get(l.split()[0], 0) + 1
    print(' '.join('%s=%d' % kv for kv in sorted(kinds.items())), '->', a.out)

if __name__ == '__main__':
    main()
