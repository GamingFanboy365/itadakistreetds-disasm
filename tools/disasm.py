import re
#!/usr/bin/env python3
"""Recursive-descent disassembler for Itadaki Street DS (AEEJ).

Produces GNU-as source for each code module (ARM9 main + ITCM/DTCM, the 24
ARM9 overlays and the ARM7) that reassembles to the original bytes.

usage: disasm.py <extract_dir> <out_dir> [--symbols config/symbols.txt]
                 [--raw config/raw_overrides.txt] [--report report.json]

Analysis:
  * seeds: entry points, static-initialiser tables, user symbols
  * every reached function is walked block by block; b/bl/blx targets are
    followed, ldr-from-pc literals are marked as data
  * literal pools / data words that point at plausible function starts
    (prologues) become new seeds, then gaps that start with a prologue
  * a function nothing references that the previous instruction runs into
    (a varargs `push {r0-r3}` entry's body, or ARM code read as Thumb) is
    banned as a function start and the module is analysed again
  * anything never reached as code is emitted as data
  * ARM9 addresses the overlays call are fed back to ARM9 as seeds and ARM9
    is analysed again
Instructions that GNU as cannot round-trip are listed in raw_overrides and
emitted as .inst.
"""
import argparse, bisect, json, os, re, struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB
from capstone import arm as A

ARM, THUMB = 0, 1

# --------------------------------------------------------------------------
# module layout

class Section:
    def __init__(self, name, vma, data, bss=0, lma=None):
        self.name, self.vma, self.data, self.bss = name, vma, data, bss
        self.lma = vma if lma is None else lma
        self.end = vma + len(data)

class Module:
    def __init__(self, name, prefix, cpu, sections, seeds, sym_prefix):
        self.name, self.prefix, self.cpu = name, prefix, cpu
        self.sections, self.seeds, self.sym_prefix = sections, seeds, sym_prefix
    def sec_at(self, a):
        for s in self.sections:
            if s.vma <= a < s.end: return s
        return None
    def byte(self, a):
        s = self.sec_at(a); return s.data[a - s.vma]
    def word(self, a):
        s = self.sec_at(a); return struct.unpack_from('<I', s.data, a - s.vma)[0]
    def contains(self, a): return self.sec_at(a) is not None

def u32(b, o): return struct.unpack_from('<I', b, o)[0]

def load_modules(src):
    L = json.load(open(os.path.join(src, 'layout.json')))
    mods = []
    # ---- ARM9
    a9 = open(os.path.join(src, 'arm9.bin'), 'rb').read()
    hdr = open(os.path.join(src, 'header.bin'), 'rb').read()
    entry9 = u32(hdr, 0x24); base9 = u32(hdr, 0x28)
    mp = struct.unpack_from('<2I', open(os.path.join(src, 'arm9_footer.bin'), 'rb').read(), 4)[0]
    al, ale, ast, bss_s, bss_e = struct.unpack_from('<5I', a9, mp)
    secs = [Section('main', base9, a9[:ast - base9], bss=bss_e - bss_s)]
    off = ast - base9
    for p in range(al - base9, ale - base9, 12):
        vma, size, bss = struct.unpack_from('<3I', a9, p)
        nm = {0x01FF8000: 'itcm', 0x027E0000: 'dtcm'}.get(vma, 'autoload_%08X' % vma)
        secs.append(Section(nm, vma, a9[off:off + size], bss=bss, lma=base9 + off)); off += size
    secs.append(Section('autoload_list', base9 + off, a9[off:], lma=base9 + off))
    mods.append(Module('arm9', 'arm9', 'arm946e-s', secs, [(entry9, ARM)], ''))
    # ---- overlays
    for o in L['overlays']:
        d = open(os.path.join(src, 'overlay', 'overlay_%04d.bin' % o['id']), 'rb').read()
        sec = Section('ov%02d' % o['id'], o['ram'], d, bss=o['bss_size'])
        seeds = []
        for a in range(o['sinit_start'], o['sinit_end'], 4):
            v = u32(d, a - o['ram'])
            if v: seeds.append((v & ~1, v & 1))
        mods.append(Module('ov%02d' % o['id'], 'ov%02d' % o['id'], 'arm946e-s', [sec], seeds, 'ov%02d_' % o['id']))
    # ---- ARM7
    a7 = open(os.path.join(src, 'arm7.bin'), 'rb').read()
    entry7 = u32(hdr, 0x34); base7 = u32(hdr, 0x38)
    # crt0 holds a pointer to the module params in its first literal pool
    mp7 = None
    for p in range(0, 0x200, 4):
        v = u32(a7, p)
        if base7 < v < base7 + len(a7) - 0x20:
            q = v - base7
            al, ale, ast = struct.unpack_from('<3I', a7, q)
            if base7 <= al < ale <= base7 + len(a7) and (ale - al) % 12 == 0 and base7 < ast < al:
                mp7 = q; break
    al, ale, ast = struct.unpack_from('<3I', a7, mp7)
    secs = [Section('main', base7, a7[:ast - base7])]
    off = ast - base7
    for p in range(al - base7, ale - base7, 12):
        vma, size, bss = struct.unpack_from('<3I', a7, p)
        nm = {0x037F8000: 'wram', 0x027E0000: 'mainram'}.get(vma, 'autoload_%08X' % vma)
        secs.append(Section(nm, vma, a7[off:off + size], bss=bss, lma=base7 + off)); off += size
    secs.append(Section('autoload_list', base7 + off, a7[off:], lma=base7 + off))
    mods.append(Module('arm7', 'arm7', 'arm7tdmi', secs, [(entry7, ARM)], 'arm7_'))
    return mods

# --------------------------------------------------------------------------
# analysis

class Insn:
    __slots__ = ('addr', 'size', 'mode', 'mn', 'ops', 'raw', 'target', 'kind', 'pool', 'cond')

# instructions that do not exist on ARMv5TE (ARM946E-S) / ARMv4T (ARM7TDMI)
_BAD = re.compile(r'^(it[te]*|cbn?z|rev|rev16|revsh|rbit|[su]xt[ab]?[bh]?(16)?|[su]xta.*|cps.*|setend|bxns|blxns|'
                  r'yield|wfe|wfi|sev|sevl|dmb|dsb|isb|clrex|ldrex.*|strex.*|srs.*|rfe.*|pkh.*|sel|usada?8|'
                  r'[su]sat(16)?|smu[as]dx?|smla[ls]?dx?|smlsl?dx?|smmul.*|smmla.*|smmls.*|movw|movt|bf[ic]|[su]bfx|mls|'
                  r'[us]h?(add|sub)(8|16)|[us]h?(asx|sax)|q(add|sub)(8|16)|q(asx|sax)|u?q(add|sub)(8|16)|uqasx|uqsax|umaal|'
                  r'ldrt?d?h?t|strht|ldrsbt|ldrsht|udiv|sdiv|hvc|smc|eret|dbg|pli|pldw|sxtab16|uxtab16|mrrc2|mcrr2|nop|'
                  r'ldaex.*|stlex.*|lda.*|stl.*|vmov|vmrs|vmsr|.*\.w)(\s|$)')

def valid_v5(ins, mode, raw):
    if _BAD.match(ins.mnemonic): return False
    if mode == THUMB:
        h = raw[0] | raw[1] << 8
        if (h & 0xFFC0) == 0x4600: return False          # mov lo, lo (v6)
        if (h & 0xFF00) == 0xBF00: return False          # hints / IT
        if (h & 0xF800) == 0xE800: return False          # BLX suffix alone
        if i_is_32(h) and ins.size == 4:
            h2 = raw[2] | raw[3] << 8
            if (h & 0xF800) != 0xF000 or (h2 & 0xE800) != 0xE800: return False   # only BL/BLX pairs
    return True

_PC_OK = re.compile(r'^(ldr\w*|add\w*|sub\w*|mov\w*|bx\w*|blx\w*|pop\w*|ldm\w*|push\w*|stm\w*)$')

def plausible(ins):
    """Stricter checks used when trial-walking a guessed function."""
    if ins.raw in (b'\0\0\0\0', b'\0\0', b'\xff\xff\xff\xff', b'\xff\xff'): return False
    if ins.mode == ARM and (ins.raw[3] >> 4) == 0xF and ins.kind != 'blx': return False   # NV condition
    if 'pc' in ins.ops.replace('[pc', '') and not _PC_OK.match(ins.mn): return False
    if 'pc' in ins.ops and ins.mn.startswith(('push', 'stm')): return False
    return True

def i_is_32(h): return (h & 0xE000) == 0xE000 and (h & 0x1800) != 0

CS = {ARM: Cs(CS_ARCH_ARM, CS_MODE_ARM), THUMB: Cs(CS_ARCH_ARM, CS_MODE_THUMB)}
for c in CS.values(): c.detail = True

def is_prologue(mod, a, mode, strict=False):
    """Heuristic: does a plausible function start at a?"""
    if not mod.contains(a): return False
    s = mod.sec_at(a)
    if mode == ARM:
        if a & 3 or a + 4 > s.end: return False
        w = mod.word(a)
        if (w & 0xFFFF4000) == 0xE92D4000: return True       # stmdb sp!, {..., lr}
        if strict: return False
        if (w & 0xFFFF0000) == 0xE92D0000 and w & 0xFFFF: return True  # stmdb sp!, {regs}
        if (w & 0xFFFFF000) == 0xE24DD000: return True       # sub sp, sp, #imm
        return False
    else:
        if a & 1 or a + 2 > s.end: return False
        h = s.data[a - s.vma] | s.data[a - s.vma + 1] << 8
        if (h & 0xFF00) == 0xB500: return True               # push {.., lr}
        if strict: return False
        if (h & 0xFF00) == 0xB400 and h & 0xFF: return True  # push {regs}
        if (h & 0xFF80) == 0xB080: return True               # sub sp, #imm
        return False

class Analyzer:
    def __init__(self, mod, extra_seeds=(), raw=frozenset(), banned=frozenset()):
        self.m = mod
        self.banned = banned     # addresses that must not start a function
        self.insns = {}          # addr -> Insn
        self.funcs = {}          # addr -> mode
        self.labels = {}         # addr -> 'local'|'data'
        self.pool = set()        # addresses of literal pool words
        self.ext_refs = {}       # addr -> mode (branch targets outside module)
        self.raw = raw
        self.seeds = list(mod.seeds) + list(extra_seeds)

    def decode(self, a, mode):
        s = self.m.sec_at(a)
        if s is None: return None
        sz = 4 if mode == ARM else 2
        if a + sz > s.end: return None
        buf = s.data[a - s.vma:a - s.vma + 4]
        try:
            i = next(CS[mode].disasm(bytes(buf), a, 1))
        except StopIteration:
            return None
        if not valid_v5(i, mode, buf): return None
        ins = Insn(); ins.addr, ins.size, ins.mode = a, i.size, mode
        ins.mn, ins.ops, ins.raw = i.mnemonic, i.op_str, bytes(buf[:i.size])
        ins.target, ins.kind, ins.pool, ins.cond = None, None, None, i.cc
        iid = i.id
        if iid in (A.ARM_INS_B, A.ARM_INS_BL, A.ARM_INS_BLX) and i.operands and i.operands[0].type == A.ARM_OP_IMM:
            ins.target = i.operands[0].imm
            ins.kind = {A.ARM_INS_B: 'b', A.ARM_INS_BL: 'bl', A.ARM_INS_BLX: 'blx'}[iid]
        elif iid in (A.ARM_INS_CBZ, A.ARM_INS_CBNZ):
            return None  # not on ARMv5
        else:
            for op in i.operands:
                if op.type == A.ARM_OP_MEM and op.mem.base == A.ARM_REG_PC and op.mem.index == 0 and \
                        iid in (A.ARM_INS_LDR,):
                    pc = (a + 8) if mode == ARM else ((a + 4) & ~3)
                    ins.pool = pc + op.mem.disp
            # end-of-flow detection
            writes_pc = False
            if iid in (A.ARM_INS_BX,): writes_pc = True
            elif iid == A.ARM_INS_POP and 'pc' in i.op_str: writes_pc = True
            elif iid in (A.ARM_INS_LDM, A.ARM_INS_LDMIB, A.ARM_INS_LDMDA, A.ARM_INS_LDMDB) and 'pc' in i.op_str: writes_pc = True
            elif i.operands and i.operands[0].type == A.ARM_OP_REG and i.operands[0].reg == A.ARM_REG_PC and \
                    iid not in (A.ARM_INS_CMP, A.ARM_INS_CMN, A.ARM_INS_TST, A.ARM_INS_TEQ, A.ARM_INS_STR):
                writes_pc = True
                if iid == A.ARM_INS_ADD and len(i.operands) >= 3 and i.operands[1].type == A.ARM_OP_REG \
                        and i.operands[1].reg == A.ARM_REG_PC:
                    ins.kind = 'switch'
                elif iid == A.ARM_INS_ADD and mode == THUMB:
                    ins.kind = 'tswitch'
            if writes_pc and ins.kind is None: ins.kind = 'ret'
        if mode == THUMB and ins.size == 4 and ins.kind not in ('bl', 'blx'):
            return None  # no Thumb-2 on these CPUs
        return ins

    def trial(self, start, mode, min_insns=1):
        """Walk a candidate function without committing; return False if it
        runs into an invalid instruction or overlaps known code mid-insn."""
        saved = (self.insns, self.pool, self.labels, self.ext_refs, self.funcs, self.todo)
        self.insns, self.pool, self.labels = dict(saved[0]), set(saved[1]), dict(saved[2])
        self.ext_refs, self.funcs, self.todo = dict(saved[3]), dict(saved[4]), []
        self.funcs[start] = mode
        before = len(self.insns)
        okay = start not in self.banned and self.walk(start, mode, strict=True)
        if len(self.insns) - before < min_insns: okay = False
        new = (self.insns, self.pool, self.labels, self.ext_refs, self.funcs, self.todo)
        self.insns, self.pool, self.labels, self.ext_refs, self.funcs, self.todo = saved
        if not okay: return False
        # commit
        self.insns, self.pool, self.labels, self.ext_refs = new[0], new[1], new[2], new[3]
        for a, m in new[4].items():
            if a not in self.funcs:
                self.funcs[a] = m
                if a != start: self.todo.append((a, m))
        return True

    def walk(self, start, mode, strict=False):
        work = [start]
        seen_local = set()
        while work:
            a = work.pop()
            while True:
                if a in self.insns:
                    break
                if a in self.pool: break
                ins = self.decode(a, mode)
                if ins is None:
                    if strict: return False
                    break
                if strict:
                    if not plausible(ins): return False
                    # overlapping an existing instruction of other size/mode
                    if (a - 2) in self.insns and self.insns[a - 2].size == 4: return False
                    if any((a + k) in self.insns for k in range(1, ins.size)): return False
                self.insns[a] = ins
                if ins.pool is not None and self.m.contains(ins.pool):
                    self.pool.add(ins.pool); self.labels.setdefault(ins.pool, 'data')
                k, t = ins.kind, ins.target
                if k in ('bl', 'blx'):
                    tm = mode if k == 'bl' else 1 - mode
                    if k == 'blx' and mode == ARM: tm = THUMB
                    if k == 'blx' and mode == THUMB: tm = ARM; t &= ~3
                    ins.target = t
                    if self.m.contains(t): self.add_func(t, tm)
                    else: self.ext_refs[t] = tm
                elif k == 'b':
                    if self.m.contains(t):
                        if t not in self.funcs: self.labels.setdefault(t, 'local')
                        work.append(t)
                    else:
                        self.ext_refs[t] = mode
                    if ins.cond in (A.ARM_CC_AL, A.ARM_CC_INVALID):
                        break
                elif k == 'switch':
                    # add pc, pc, rX, lsl #2  -> following words are branches
                    # If it is guarded by `cmp rX, #N` + `addls`, the table has
                    # exactly N+1 entries after the default slot; entries may be
                    # any single instruction (often `ldm/pop {..., pc}`).
                    # The compiler may schedule a few instructions between the
                    # cmp and the addls; skip back over ones that leave rX alone.
                    mreg = re.match(r'pc, pc, (\w+), lsl #2$', ins.ops)
                    mcmp = None
                    for back in range(1, 11):
                        prev = self.insns.get(a - 4 * back)
                        if prev is None or mreg is None: break
                        if prev.mn == 'cmp':
                            mcmp = re.match(r'(\w+), #(0x[0-9a-f]+|\d+)$', prev.ops)
                            break
                        reads_only = prev.mn.startswith(('str', 'stm', 'push', 'cmn', 'tst', 'teq'))
                        if prev.kind is not None: break
                        if not reads_only and prev.ops.split(',')[0].strip() == mreg.group(1): break
                        if '{' in prev.ops and not prev.mn.startswith(('stm', 'push')): break
                    if mreg and mcmp and mcmp.group(1) == mreg.group(1) and ins.cond == A.ARM_CC_LS:
                        n = int(mcmp.group(2), 0) + 1
                        for b in range(a + 4, a + 8 + 4 * n, 4):
                            if self.decode(b, mode) is None: break
                            work.append(b); self.labels.setdefault(b, 'local')
                        break
                    b = a + 4
                    while True:
                        j = self.decode(b, mode)
                        if j is None or j.kind != 'b' or j.cond not in (A.ARM_CC_AL, A.ARM_CC_INVALID): break
                        work.append(b); self.labels.setdefault(b, 'local')
                        b += 4
                    break
                elif k in ('ret', 'tswitch'):
                    if ins.cond in (A.ARM_CC_AL, A.ARM_CC_INVALID): break
                a += ins.size
                # don't run into a literal pool word
                if a in self.pool: break
        return True

    def add_func(self, a, mode):
        if a not in self.funcs and self.m.contains(a) and a not in self.banned:
            self.funcs[a] = mode
            self.todo.append((a, mode))

    def run(self):
        self.todo = []
        for a, m in self.seeds: self.add_func(a, m)
        rounds = 0
        while True:
            while self.todo:
                a, m = self.todo.pop()
                if a in self.insns and self.insns[a].mode != m:
                    continue
                self.walk(a, m)
            rounds += 1
            new = self.scan_pointers()
            if not new:
                new = self.scan_gap_pointers()
            if not new:
                new = self.scan_gaps()
            if not new: break
        self.labels = {a: k for a, k in self.labels.items() if a not in self.funcs}

    def fallthrough_funcs(self):
        """Functions nothing branches to or points at whose previous
        instruction runs straight into them: the gap scan found a prologue
        inside a function before the code leading to it was reached (a
        varargs `push {r0-r3}` entry, or ARM code read as Thumb)."""
        refs = {i.target & ~1 for i in self.insns.values()
                if i.kind in ('bl', 'blx', 'b') and i.target is not None}
        for s in self.m.sections:
            for p in range(s.vma, s.end - 3, 4):
                if p not in self.insns: refs.add(u32(s.data, p - s.vma) & ~1)
        seeds = {a for a, _ in self.seeds}
        out = set()
        for g in self.funcs:
            if g in refs or g in seeds: continue
            prev = next((self.insns[g - sz] for sz in (4, 2)
                         if g - sz in self.insns and self.insns[g - sz].size == sz), None)
            if prev is None: continue
            if prev.kind in ('b', 'ret', 'switch', 'tswitch') and prev.cond in (A.ARM_CC_AL, A.ARM_CC_INVALID):
                continue
            out.add(g)
        return out

    def covered(self, a):
        return a in self.insns or a in self.pool

    def scan_pointers(self):
        n = 0
        for s in self.m.sections:
            for p in range(s.vma, s.end - 3, 4):
                if p in self.insns: continue
                v = s.data[p - s.vma] | s.data[p - s.vma + 1] << 8 | s.data[p - s.vma + 2] << 16 | s.data[p - s.vma + 3] << 24
                mode = v & 1; t = v & ~1
                if t in self.funcs or t in self.insns or not self.m.contains(t): continue
                if self.covered_any(t): continue
                if is_prologue(self.m, t, mode, strict=True) and self.trial(t, mode):
                    n += 1
        return n

    def gap_starts(self):
        """Addresses where unclassified bytes begin right after code/pool."""
        starts = set()
        for s in self.m.sections:
            a = s.vma; prev = True
            while a < s.end:
                if a in self.insns:
                    a += self.insns[a].size; prev = True; continue
                if a in self.pool:
                    a += 4; prev = True; continue
                if prev: starts.add(a)
                prev = False
                a += 2
        return starts

    def scan_gap_pointers(self):
        """Pointers (in data or pools) to the first byte of a gap that follows
        known code are almost always functions without a push prologue
        (leaf handlers in jump tables, vtable thunks)."""
        gs = self.gap_starts()
        n = 0
        for s in self.m.sections:
            for p in range(s.vma, s.end - 3, 4):
                if p in self.insns: continue
                v = u32(s.data, p - s.vma)
                mode = v & 1; t = v & ~1
                if t not in gs or t in self.funcs: continue
                if mode == ARM and t & 3: continue
                if self.trial(t, mode):
                    n += 1; gs.discard(t)
        return n

    def covered_any(self, t):
        return t in self.insns or (t & ~3) in self.pool

    def scan_gaps(self):
        n = 0
        for s in self.m.sections:
            a = s.vma
            while a < s.end:
                if self.covered(a) or (a in self.insns):
                    a += self.insns[a].size if a in self.insns else 4; continue
                # inside an instruction?
                if a - 2 in self.insns and self.insns[a - 2].size == 4: a += 2; continue
                for mode in (ARM, THUMB):
                    if is_prologue(self.m, a, mode, strict=True) and a not in self.funcs and self.trial(a, mode, min_insns=4):
                        n += 1; break
                a += 2
        return n

# --------------------------------------------------------------------------
# emission

def analyse(mod, extra_seeds=(), not_code=()):
    """Analyse mod, then again with any fall-through functions banned as
    function starts, until none are left. not_code addresses (seeds.txt
    mode "data") are never function starts."""
    banned = set(not_code)
    while True:
        an = Analyzer(mod, extra_seeds, banned=frozenset(banned))
        an.run()
        new = an.fallthrough_funcs() - banned
        if not new: return an
        banned |= new

def fmt_hex(v): return '0x%08X' % v

class Namer:
    """Global symbol naming across modules."""
    def __init__(self, user):
        self.user = user      # (module, addr) -> name
    def func(self, mod, a, mode=ARM):
        n = self.user.get((mod.name, a))
        if n: return n
        return '%sfunc_%08X' % (mod.sym_prefix, a)
    def data(self, mod, a):
        n = self.user.get((mod.name, a))
        if n: return n
        return '%sdata_%08X' % (mod.sym_prefix, a)
    def local(self, mod, a):
        return '.L_%08X' % a

def load_symbols(path):
    user = {}
    if path and os.path.exists(path):
        for line in open(path):
            line = line.split('#')[0].strip()
            if not line: continue
            mod, addr, name = line.split()[:3]
            user[(mod, int(addr, 16))] = name
    return user

def load_raw(path):
    raw = {}
    if path and os.path.exists(path):
        for line in open(path):
            line = line.split('#')[0].strip()
            if not line: continue
            mod, addr = line.split()[:2]
            raw.setdefault(mod, set()).add(int(addr, 16))
    return raw

BR_RE = re.compile(r'#(-?0x[0-9a-fA-F]+|-?\d+)$')

class Emitter:
    def __init__(self, an, namer, modmap, ext_lookup):
        self.an, self.m, self.nm = an, an.m, namer
        self.modmap = modmap
        self.ext_lookup = ext_lookup
        self.externs = {}   # name -> (addr, mode)

    def sym_for(self, a, want_mode=None):
        an = self.an
        if a in an.funcs: return self.nm.func(self.m, a, an.funcs[a])
        if a in an.labels:
            if an.labels[a] == 'local' and a in an.insns: return self.nm.local(self.m, a)
            return self.nm.data(self.m, a)
        return None

    def ext_name(self, a, mode):
        name, mode2 = self.ext_lookup(self.m, a, mode)
        self.externs[name] = (a, mode2)
        return name

    def insn_text(self, ins):
        an = self.an
        if ins.addr in self.raw_set:
            return None
        mn, ops = ins.mn, ins.ops
        if ins.target is not None:
            t = ins.target
            if self.m.contains(t):
                name = self.sym_for(t) or self.nm.local(self.m, t)
                if (t not in an.funcs and t not in an.labels) or t in self.interior:
                    return None
            else:
                name = self.ext_name(t, an.ext_refs.get(t, ins.mode))
            return '%s %s' % (mn, name)
        if ins.mode == THUMB and ins.size == 2:
            h = ins.raw[0] | ins.raw[1] << 8
            # add/sub rd, rn, #imm3 with rd == rn: GAS would pick the imm8 form
            if (h & 0xFC00) in (0x1C00, 0x1E00) and (h & 7) == ((h >> 3) & 7):
                return '.inst.n 0x%04X @ %s %s (imm3 form)' % (h, mn, ops)
        if mn.startswith('adr'):
            cond = mn[3:]
            if ins.mode == THUMB:
                h = ins.raw[0] | ins.raw[1] << 8
                return 'add r%d, pc, #0x%X' % ((h >> 8) & 7, (h & 0xFF) * 4)
            w = struct.unpack('<I', ins.raw)[0]
            imm = w & 0xFF; rot = ((w >> 8) & 0xF) * 2
            val = ((imm >> rot) | (imm << (32 - rot))) & 0xFFFFFFFF
            op = 'add' if (w >> 21) & 0xF == 4 else 'sub'
            return '%s%s r%d, pc, #0x%X' % (op, cond, (w >> 12) & 0xF, val)
        if ins.pool is not None and self.m.contains(ins.pool):
            name = self.sym_for(ins.pool)
            if name:
                ops = re.sub(r'\[pc(, #-?(0x[0-9a-f]+|\d+))?\]', name, ops)
        return ('%s %s' % (mn, ops)).strip()

    CHUNK = 0x8000

    def unsafe_boundaries(self):
        """Function starts that some local reference (branch to a .L label or
        pc-relative literal load) spans; files may not be split there."""
        an = self.an
        starts = sorted(an.funcs)
        diff = [0] * (len(starts) + 1)
        for ins in an.insns.values():
            for t in (ins.target, ins.pool):
                if t is None or not self.m.contains(t) or t in an.funcs: continue
                lo, hi = min(ins.addr, t), max(ins.addr, t)
                i = bisect.bisect_right(starts, lo); j = bisect.bisect_right(starts, hi)
                if i < j: diff[i] += 1; diff[j] -= 1
        bad, c = set(), 0
        for k, f in enumerate(starts):
            c += diff[k]
            if c: bad.add(f)
        return bad

    def emit(self, out_dir, raw_set):
        """Write one .s file per ~CHUNK bytes; returns (externs, file list)."""
        self.raw_set = raw_set
        an, m = self.an, self.m
        bad = self.unsafe_boundaries()
        files = []
        L = []
        w = L.append
        cur = {'start': None}

        def open_chunk(sec, addr):
            if L: flush()
            cur['start'] = addr; cur['sec'] = sec
            w('@ %s %s 0x%08X - generated by tools/disasm.py' % (m.name, sec.name, addr))
            w('\t.include "macros.inc"')
            w('\t.include "%s_externs.inc"' % m.name)
            w('')
            w('\t.section .%s, "%s"' % (sec.name, 'a' if sec.name == 'autoload_list' else 'ax'))
            w('')

        def flush():
            fn = '%s_%08X.s' % (cur['sec'].name, cur['start'])
            open(os.path.join(out_dir, fn), 'w').write('\n'.join(L) + '\n')
            files.append(fn); L.clear()

        for s in m.sections:
            open_chunk(s, s.vma)
            mode = None
            a = s.vma
            while a < s.end:
                if a in an.funcs:
                    if a - cur['start'] >= self.CHUNK and a not in bad and not a & 3:
                        open_chunk(s, a)
                    fm = an.funcs[a]
                    name = self.nm.func(m, a, fm)
                    w('')
                    w('\t%s_func_start %s' % ('arm' if fm == ARM else 'thumb', name))
                    w('%s: @ 0x%08X' % (name, a))
                    mode = fm
                elif a in an.labels:
                    nm = self.sym_for(a)
                    if a in an.insns and an.labels[a] == 'local':
                        w('%s:' % nm)
                    else:
                        w('\t.global %s' % nm)
                        w('%s: @ 0x%08X' % (nm, a))
                if a in an.insns:
                    ins = an.insns[a]
                    if ins.mode != mode:
                        w('\t.arm' if ins.mode == ARM else '\t.thumb'); mode = ins.mode
                    txt = self.insn_text(ins)
                    if txt is None:
                        if ins.mode == THUMB and ins.size == 4:
                            w('\t.inst.n 0x%04X, 0x%04X' % struct.unpack('<2H', ins.raw))
                        elif ins.mode == THUMB:
                            w('\t.inst.n 0x%04X' % struct.unpack('<H', ins.raw))
                        else:
                            w('\t.inst 0x%08X' % struct.unpack('<I', ins.raw))
                    else:
                        w('\t' + txt)
                    a += ins.size
                    continue
                nxt = self.next_interesting(a, s.end)
                self.emit_data(w, s, a, nxt)
                a = nxt
        flush()
        return self.externs, files

    def next_interesting(self, a, end):
        an = self.an
        b = a + 1
        keys = self.sorted_keys
        i = bisect.bisect_right(keys, a)
        return min(keys[i] if i < len(keys) else end, end)

    def emit_data(self, w, s, a, end):
        an, m = self.an, self.m
        while a < end:
            if a & 3 or a + 4 > end:
                n = min(end, (a + 4) & ~3) - a
                w('\t.byte ' + ', '.join('0x%02X' % b for b in s.data[a - s.vma:a - s.vma + n]))
                a += n; continue
            v = u32(s.data, a - s.vma)
            sym = None
            t = v & ~1 if v & 1 else v
            if self.m.contains(v & ~1) and (v & ~1) in an.funcs and an.funcs[v & ~1] == (v & 1):
                sym = self.sym_for(v & ~1)
            elif self.m.contains(v) and v in an.labels and an.labels[v] == 'data':
                sym = self.sym_for(v)
            w('\t.word %s' % (sym if sym else '0x%08X' % v))
            a += 4

    def prepare(self):
        an = self.an
        self.interior = set()
        for i in an.insns.values():
            for k in range(1, i.size): self.interior.add(i.addr + k)
        keys = set(an.insns) | set(an.funcs) | set(an.labels)
        keys -= self.interior
        self.sorted_keys = sorted(keys)

# --------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--symbols', default='config/symbols.txt')
    ap.add_argument('--raw', default='config/raw_overrides.txt')
    ap.add_argument('--seeds', default='config/seeds.txt')
    ap.add_argument('--report')
    ap.add_argument('--only')
    a = ap.parse_args()
    mods = load_modules(a.src)
    user = load_symbols(a.symbols)
    raw = load_raw(a.raw)
    extra = {}
    not_code = {}
    if os.path.exists(a.seeds):
        for line in open(a.seeds):
            line = line.split('#')[0].strip()
            if not line: continue
            mn, addr, md = line.split()[:3]
            if md.lower() == 'data':
                not_code.setdefault(mn, set()).add(int(addr, 16)); continue
            extra.setdefault(mn, []).append((int(addr, 16), THUMB if md.lower().startswith('t') else ARM))
    namer = Namer(user)
    ans = {}
    for m in mods:
        an = analyse(m, extra.get(m.name, ()), not_code.get(m.name, ()))
        for (mn, addr), nm in user.items():
            if mn == m.name and m.contains(addr) and addr not in an.funcs:
                an.labels.setdefault(addr, 'data')
        ans[m.name] = an
    # Overlays call into ARM9 at addresses ARM9's own pass may not reach
    # (code only called from overlays, or misread as data). Feed those call
    # targets back to ARM9 as entry points and analyse it again.
    if 'arm9' in ans:
        a9 = ans['arm9']
        back = {}
        for n, an in ans.items():
            if not n.startswith('ov'): continue
            for t, md in an.ext_refs.items():
                if a9.m.contains(t) and t not in a9.funcs: back.setdefault(t, md)
        if back:
            m9 = a9.m
            an = analyse(m9, list(extra.get('arm9', ())) + sorted(back.items()), not_code.get('arm9', ()))
            for (mn, addr), nm in user.items():
                if mn == 'arm9' and m9.contains(addr) and addr not in an.funcs:
                    an.labels.setdefault(addr, 'data')
            ans['arm9'] = an
    byname = {m.name: m for m in mods}

    def ext_lookup(mod, addr, mode):
        # ARM9 overlays may call ARM9 main/ITCM; overlays 4-23 may call overlay 1 etc.
        if mod.name.startswith('ov') or mod.name == 'arm9':
            cands = ['arm9'] if mod.name.startswith('ov') else []
            cands += [n for n in ans if n.startswith('ov') and n != mod.name]
            for n in cands:
                an = ans[n]
                if an.m.contains(addr) and addr in an.funcs:
                    if n == 'arm9' or sum(1 for k in ans if k.startswith('ov') and ans[k].m.contains(addr)) == 1:
                        return namer.func(an.m, addr, an.funcs[addr]), an.funcs[addr]
            return ('ext_%s_%08X' % ('thumb' if mode else 'arm', addr)), mode
        return ('ext_%08X' % addr), mode

    os.makedirs(a.out, exist_ok=True)
    report = {}
    for m in mods:
        if a.only and m.name != a.only: continue
        an = ans[m.name]
        an.m.cpu
        em = Emitter(an, namer, byname, ext_lookup)
        em.prepare()
        od = os.path.join(a.out, m.name)
        os.makedirs(od, exist_ok=True)
        for f in os.listdir(od):
            if f.endswith('.s'): os.remove(os.path.join(od, f))
        ext, files = em.emit(od, raw.get(m.name, set()))
        with open(os.path.join(od, 'files.txt'), 'w') as f:
            f.write(''.join(x + '\n' for x in files))
        with open(os.path.join(od, m.name + '_externs.inc'), 'w') as f:
            for name, (addr, md) in sorted(ext.items(), key=lambda x: x[1][0]):
                if md == THUMB: f.write('\t.thumb_set %s, 0x%08X\n\t.type %s, %%function\n' % (name, addr | 1, name))
                else: f.write('\t.set %s, 0x%08X\n\t.type %s, %%function\n' % (name, addr, name))
        with open(os.path.join(od, m.name + '.ld'), 'w') as f:
            f.write('SECTIONS\n{\n')
            for sec in m.sections:
                f.write('\t.%s 0x%08X : AT(0x%08X) { *(.%s) }\n' % (sec.name, sec.vma, sec.lma, sec.name))
            f.write('}\n')
        total = sum(len(s.data) for s in m.sections)
        code = sum(i.size for i in an.insns.values())
        report[m.name] = {'bytes': total, 'code_bytes': code, 'functions': len(an.funcs),
                          'arm_funcs': sum(1 for v in an.funcs.values() if v == ARM),
                          'thumb_funcs': sum(1 for v in an.funcs.values() if v == THUMB)}
        print('%-6s %8d bytes  %6d funcs  code %5.1f%%' % (m.name, total, len(an.funcs), 100.0 * code / total))
    if a.report: json.dump(report, open(a.report, 'w'), indent=1)

if __name__ == '__main__':
    main()
