#!/usr/bin/env python3
"""Link the English patch's resident hacks and write their branches.

usage: hacks.py <arm9.bin> <out arm9.bin> <out resident.bin> [--overlays <dir> <out dir>]

The files in RESIDENT (english/hacks/) are assembled and linked together at
0x02256FE0, the address of the block english/tools/strings.py adds to the
ARM9 binary (a third autoload entry copies it there at boot).  Their code
goes to <out resident.bin>, which strings.py puts at the start of that block.

Each file lists the game instructions it replaces with PATCH_BL, PATCH_B and
PATCH_WORD (english/hacks/patch.inc): the address, the word that must be
there and the new instruction; PATCH_OV_BL, PATCH_OV_B and PATCH_OV_WORD name an overlay
too, read from the first --overlays directory and written, patched, to the
second.  Every old word is checked before anything is written.  Font_Utf16ToGlyph and Vwf10_Widths (english/hacks/vwf10.s, placed
by font10.py, which must run first) are given to the linker as symbols.
"""
import argparse, json, os, struct, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import font10  # noqa: E402

ARM9 = 0x02000000
RESIDENT_AT = 0x02256FE0
RESIDENT = ['vwf10_measure.s', 'strptr.s', 'panels.s', 'mapselect.s', 'casino.s', 'names.s', 'namekbd.s', 'timecolon.s', 'msgbudget.s']
SYMBOLS = {'Font_Utf16ToGlyph': 0x02042FC8}

def link():
    hdir = os.path.join(ENG, 'hacks')
    _, table = font10.assemble()
    syms = dict(SYMBOLS, Vwf10_Widths=ARM9 + font10.HOOK + table)
    with tempfile.TemporaryDirectory() as t:
        objs = []
        for s in RESIDENT:
            o = os.path.join(t, s + '.o')
            subprocess.check_call(['arm-none-eabi-as', '-mcpu=arm946e-s', '-I', hdir,
                                   os.path.join(hdir, s), '-o', o])
            objs.append(o)
        elf = os.path.join(t, 'resident.elf')
        cmd = ['arm-none-eabi-ld', '-Ttext=0x%X' % RESIDENT_AT, '-e', '0x%X' % RESIDENT_AT]
        for k, v in syms.items(): cmd += ['--defsym', '%s=0x%X' % (k, v)]
        subprocess.check_call(cmd + objs + ['-o', elf])
        code, patches = os.path.join(t, 'code.bin'), os.path.join(t, 'patch.bin')
        subprocess.check_call(['arm-none-eabi-objcopy', '-O', 'binary', '-j', '.text', elf, code])
        subprocess.check_call(['arm-none-eabi-objcopy', '-O', 'binary', '-j', '.patch', elf, patches])
        p = open(patches, 'rb').read()
        return open(code, 'rb').read(), [struct.unpack_from('<4I', p, i) for i in range(0, len(p), 16)]

def apply(mods, patches):
    """mods: {None: (base, arm9 bytearray), ov: (base, bytearray)}"""
    def at_of(at, ov):
        base, d = mods[ov]
        if not 0 <= at - base <= len(d) - 4: sys.exit('%08X is outside %s' % (at, 'arm9' if ov is None else 'overlay %d' % ov))
        return d, at - base
    todo = []
    for at, was, to, kind in patches:
        ov = (kind >> 8) - 1 if kind >> 8 else None
        d, off = at_of(at, ov)
        if struct.unpack_from('<I', d, off)[0] != was:
            sys.exit('%08X%s is not %08X' % (at, '' if ov is None else ' (overlay %d)' % ov, was))
        todo.append((d, off, at, to, kind & 0xFF))
    for d, off, at, to, kind in todo:
        if kind == 2: new = to
        else: new = (0xEB000000 if kind == 0 else 0xEA000000) | (((to - at - 8) >> 2) & 0xFFFFFF)
        struct.pack_into('<I', d, off, new)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('arm9'); ap.add_argument('out'); ap.add_argument('resident')
    ap.add_argument('--overlays', nargs=2, metavar=('DIR', 'OUT_DIR'))
    ap.add_argument('--layout', help='layout.json of the extracted ROM (overlay load addresses)')
    a = ap.parse_args()
    code, patches = link()
    mods = {None: (ARM9, bytearray(open(a.arm9, 'rb').read()))}
    ovs = sorted({(k >> 8) - 1 for *_, k in patches if k >> 8})
    if ovs:
        if not (a.overlays and a.layout): sys.exit('overlay patches need --overlays and --layout')
        ram = {o['id']: o['ram'] for o in json.load(open(a.layout))['overlays']}
        for ov in ovs:
            mods[ov] = (ram[ov], bytearray(open(os.path.join(a.overlays[0], 'overlay_%04d.bin' % ov), 'rb').read()))
    apply(mods, patches)
    open(a.out, 'wb').write(mods[None][1])
    open(a.resident, 'wb').write(code)
    for ov in ovs:
        os.makedirs(a.overlays[1], exist_ok=True)
        open(os.path.join(a.overlays[1], 'overlay_%04d.bin' % ov), 'wb').write(mods[ov][1])
    print('hacks: %d bytes of code for %08X, %d words patched (%d in overlays %s)'
          % (len(code), RESIDENT_AT, len(patches), sum(1 for *_, k in patches if k >> 8),
             ', '.join(map(str, ovs)) or '-'))

if __name__ == '__main__':
    main()
