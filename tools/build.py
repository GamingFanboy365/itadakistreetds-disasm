#!/usr/bin/env python3
"""Assemble every module from asm/ and pack a ROM.

usage: build.py <extract_dir> <asm_dir> <build_dir> <out.nds>
"""
import os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import disasm, verify

def main(src, asm, build, out):
    mods = disasm.load_modules(src)
    ovd = os.path.join(build, 'overlay'); os.makedirs(ovd, exist_ok=True)
    for m in mods:
        b = verify.build_module(asm, build, m.name, m.cpu)
        if b is None: sys.exit('failed to build ' + m.name)
        if m.name.startswith('ov'):
            shutil.copy(b, os.path.join(ovd, 'overlay_%04d.bin' % int(m.name[2:])))
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.check_call([sys.executable, os.path.join(here, 'ndsbuild.py'), src, out,
                           '--arm9', os.path.join(build, 'arm9.bin'), '--arm7', os.path.join(build, 'arm7.bin'),
                           '--overlay-dir', ovd])

if __name__ == '__main__':
    main(*sys.argv[1:5])
