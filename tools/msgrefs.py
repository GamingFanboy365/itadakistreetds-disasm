#!/usr/bin/env python3
"""List the message IDs code passes to the message loaders, with the text.

usage: tools/msgrefs.py [module ...]      (default: every module)

Wrappers that pass a message ID straight through from one of their own
arguments (including variadic ones that keep r0-r3 on the stack) are found
automatically and their call sites are resolved too.

For each call to a known loader, the argument registers are recovered from
the instructions just before the call (mov/mvn immediates, literal-pool
loads, mov+orr/add pairs). Calls whose ID is computed at run time are listed
with '?'. Output: module function call-site file index text...
"""
import glob, os, re, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import msgtool  # noqa: E402

EXTRACT = os.path.join(ROOT, 'build', 'extract')
ARM9 = open(os.path.join(EXTRACT, 'arm9.bin'), 'rb').read()

# loader name -> how to read the message reference from its arguments
LOADERS = {
    'Msg_InitAndLoadString': ('id', 'r1'),
    'Msg_LoadString': ('id', 'r1'),
    'Msg_InitAndLoadTalkString': ('talk', 'r1', 'r2'),
    'Msg_LoadTalkString': ('talk', 'r1', 'r2'),
}

def ptr_table(addr, count=None):
    out, o = [], addr - 0x02000000
    while count is None or len(out) < count:
        w = struct.unpack_from('<I', ARM9, o)[0]
        if not (0x02000000 <= w < 0x02000000 + len(ARM9)):
            break
        e = ARM9.find(b'\0', w - 0x02000000)
        out.append(ARM9[w - 0x02000000:e].decode('latin1'))
        o += 4
    return out

def sym_addr(name):
    for line in open(os.path.join(ROOT, 'config', 'symbols.txt')):
        p = line.split('#')[0].split()
        if len(p) >= 3 and p[2] == name:
            return int(p[1], 16)
    raise KeyError(name)

MSG_FILES = ptr_table(sym_addr('gMsgFilePaths'))
TALK_FILES = ptr_table(sym_addr('gTalkMsgFilePaths'))
CM = msgtool.load_charmap()
_cache = {}

def text(path, idx):
    if path not in _cache:
        p = os.path.join(EXTRACT, 'files', path.lstrip('/'))
        try:
            _cache[path] = msgtool.parse(open(p, 'rb').read())
        except (OSError, AssertionError, struct.error):
            _cache[path] = None
    msgs = _cache[path]
    if msgs is None or not (0 <= idx < len(msgs)):
        return '<no such message>'
    return msgtool.decode(msgs[idx], CM).replace('\n', ' ')

def parse_asm(mod):
    """-> words {label: value}, funcs [(name, [lines])]; labels kept as lines."""
    words, funcs = {}, []
    cur = None
    for f in sorted(glob.glob(os.path.join(ROOT, 'asm', mod, '*.s'))):
        lines = open(f).read().split('\n')
        for i, line in enumerate(lines):
            m = re.match(r'(\w*data_[0-9A-F]+): @', line)
            if m and i + 1 < len(lines):
                w = re.match(r'\s*\.word 0x([0-9A-F]+)$', lines[i + 1])
                if w:
                    words[m.group(1)] = int(w.group(1), 16)
            m = re.match(r'(\w+): @ 0x([0-9A-F]+)', line)
            if m and 'data_' not in m.group(1):
                cur = [m.group(1), []]
                funcs.append(cur)
            elif cur is not None and line.startswith('.L'):
                cur[1].append('LABEL')
            elif cur is not None and line.startswith('\t') and not line.startswith('\t.'):
                cur[1].append(line.strip())
    return words, funcs

REGLIST = re.compile(r'\{([^}]*)\}')

def frame(body):
    """(saves_args, bytes pushed after the r0-r3 push, sub sp) from the prologue."""
    saves, pushed, sub = False, 0, 0
    for p in body[:4]:
        m = re.match(r'(?:push|stmdb sp!,)\s*(\{[^}]*\})', p)
        if m:
            regs = [r.strip() for r in REGLIST.search(p).group(1).split(',')]
            if regs == ['r0', 'r1', 'r2', 'r3'] and not saves and pushed == 0:
                saves = True
            else:
                pushed += 4 * len(regs)
            continue
        m = re.match(r'sub sp, sp, #(0x[0-9a-f]+|\d+)$', p)
        if m:
            sub += int(m.group(1), 0)
    return saves, pushed, sub

def writes(p, reg):
    m = re.match(r'(\w+)\s+(\w+)(?:,|$)', p)
    if not m:
        return False
    op = m.group(1)
    if op.startswith(('str', 'cmp', 'cmn', 'tst', 'teq', 'b', 'push', 'stm')):
        return op.startswith('bl') and reg in ('r0', 'r1', 'r2', 'r3', 'ip', 'lr')
    if op.startswith(('pop', 'ldm')):
        return reg in p
    return m.group(2) == reg

def trace(body, i, reg, words, fr):
    """Where does `reg` at body[i] come from?  ('const', v) / ('arg', k) / None.
    Straight-line only: crossing a label or call gives None (except for
    arguments, which must be unmodified everywhere before the call)."""
    val = None
    j = i - 1
    while j >= 0:
        p = body[j]
        if p == 'LABEL' or re.match(r'(b|bx)\b', p):
            break
        if re.match(r'(bl|blx)\b', p):
            if reg in ('r0', 'r1', 'r2', 'r3', 'ip', 'lr'):
                break
            j -= 1
            continue
        if writes(p, reg):
            m = re.match(r'(mov|mvn)\s+\w+, #(0x[0-9a-f]+|\d+)$', p)
            if m:
                v = int(m.group(2), 0)
                return ('const', (~v & 0xFFFFFFFF) if m.group(1) == 'mvn' else v)
            m = re.match(r'ldr\s+\w+, (\w*data_[0-9A-F]+)$', p)
            if m and m.group(1) in words:
                return ('const', words[m.group(1)])
            m = re.match(r'mov\s+\w+, (r\d+|ip|sb|sl|fp)$', p)
            if m:
                return trace(body, j, m.group(1), words, fr)
            m = re.match(r'(orr|add)\s+\w+, (\w+), #(0x[0-9a-f]+|\d+)$', p)
            if m:
                base = trace(body, j, m.group(2), words, fr)
                if base and base[0] == 'const':
                    v = int(m.group(3), 0)
                    return ('const', (base[1] | v) if m.group(1) == 'orr' else (base[1] + v) & 0xFFFFFFFF)
                return None
            m = re.match(r'ldr\s+\w+, \[sp, #(0x[0-9a-f]+|\d+)\]$', p)
            if m and fr[0]:
                k = (int(m.group(1), 0) - fr[1] - fr[2]) // 4
                if 0 <= k and not any(re.match(r'(sub|add) sp', q) for q in body[4:j]):
                    return ('arg', k)
            return None
        j -= 1
    # reached a label/call/start: an argument register untouched before here?
    if reg in ('r0', 'r1', 'r2', 'r3') and not any(writes(q, reg) or q.startswith(('bl ', 'blx ')) for q in body[:i]):
        return ('arg', int(reg[1]))
    return None

def stack_arg(body, i, k, words):
    """Constant stored as outgoing stack argument k (k >= 4) before body[i]."""
    off = 4 * (k - 4)
    j = i - 1
    while j >= 0 and body[j] != 'LABEL' and not re.match(r'(b|bx|bl|blx)\b', body[j]):
        m = re.match(r'str\s+(\w+), \[sp(?:, #(0x[0-9a-f]+|\d+))?\]$', body[j])
        if m and int(m.group(2) or '0', 0) == off:
            return trace(body, j, m.group(1), words, (False, 0, 0))
        j -= 1
    return None

def argval(body, i, k, words, fr):
    if k < 4:
        return trace(body, i, 'r%d' % k, words, fr)
    return stack_arg(body, i, k, words)

def main():
    mods = sys.argv[1:] or sorted(os.listdir(os.path.join(ROOT, 'asm')))
    allmods = sorted(m for m in os.listdir(os.path.join(ROOT, 'asm')) if os.path.isdir(os.path.join(ROOT, 'asm', m)))
    parsed = {m: parse_asm(m) for m in allmods}
    # loaders: name -> (kind, [arg indices]); grow through pass-through wrappers
    loaders = {'Msg_LoadString': ('id', [1]), 'Msg_LoadTalkString': ('talk', [1, 2])}
    changed = True
    while changed:
        changed = False
        for m in allmods:
            words, funcs = parsed[m]
            for name, body in funcs:
                fr = frame(body)
                for i, ins in enumerate(body):
                    c = re.match(r'(?:bl|blx)\s+(\w+)$', ins)
                    if not c or c.group(1) not in loaders or c.group(1) == name:
                        continue
                    kind, idx = loaders[c.group(1)]
                    src = [argval(body, i, k, words, fr) for k in idx]
                    if all(s and s[0] == 'arg' for s in src):
                        new = (kind, [s[1] for s in src])
                        if loaders.get(name) != new and name not in ('Msg_LoadString', 'Msg_LoadTalkString'):
                            loaders[name] = new
                            changed = True
    for m in mods:
        if m not in parsed:
            continue
        words, funcs = parsed[m]
        for name, body in funcs:
            fr = frame(body)
            for i, ins in enumerate(body):
                c = re.match(r'(?:bl|blx)\s+(\w+)$', ins)
                if not c or c.group(1) not in loaders:
                    continue
                kind, idx = loaders[c.group(1)]
                src = [argval(body, i, k, words, fr) for k in idx]
                if not all(s and s[0] == 'const' for s in src):
                    continue
                if kind == 'id':
                    v = src[0][1]
                    fi, mi = (v >> 12) & 0xFF, v & 0xFFF
                    path = MSG_FILES[fi] if fi < len(MSG_FILES) else '?'
                else:
                    fi, mi = src[0][1], src[1][1]
                    path = TALK_FILES[fi] if fi < len(TALK_FILES) else '?'
                print('%s\t%s\t%s\t%s\t%d\t%s' % (m, name, c.group(1), path, mi, text(path, mi)[:90]))
    if '--loaders' in os.environ.get('MSGREFS', ''):
        for k, v in sorted(loaders.items()):
            print('# loader', k, v, file=sys.stderr)

if __name__ == '__main__':
    main()
