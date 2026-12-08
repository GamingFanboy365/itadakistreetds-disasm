#!/usr/bin/env python3
"""Build the English ROM and its patches on top of the Japanese build.

usage: build.py [--extract build/extract] [--base build/itadaki.nds] [--out build/english]

Steps:
  1. every english/text/<path>.txt (a msgtool.py script, <path> as under the
     ROM's files/ directory, e.g. english/text/msg/GameSysMsg.txt) is built
     against the original <path>.itms into <out>/files/<path>.itms;
  2. ndsbuild.py packs the ROM from the extracted parts with those files
     -> <out>/itadaki_en.nds (files that grew move after the last used byte);
  3. mkpatch.py writes <out>/itadaki_en.bps (and .ips when IPS can express it)
     against the matching Japanese ROM.

asm/, config/ and the Japanese build are never modified.
"""
import argparse, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.dirname(HERE)
ROOT = os.path.dirname(ENG)

def run(*cmd):
    subprocess.check_call([sys.executable] + list(cmd))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--extract', default=os.path.join(ROOT, 'build', 'extract'))
    ap.add_argument('--base', default=os.path.join(ROOT, 'build', 'itadaki.nds'))
    ap.add_argument('--out', default=os.path.join(ROOT, 'build', 'english'))
    a = ap.parse_args()
    files_out = os.path.join(a.out, 'files')
    shutil.rmtree(files_out, ignore_errors=True)   # no leftovers from removed translations
    os.makedirs(files_out)

    text_dir = os.path.join(ENG, 'text')
    n = 0
    for dp, _, fns in os.walk(text_dir):
        for fn in sorted(fns):
            if not fn.endswith('.txt'): continue
            rel = os.path.relpath(os.path.join(dp, fn), text_dir)[:-4] + '.itms'
            tmpl = os.path.join(a.extract, 'files', rel)
            if not os.path.exists(tmpl):
                sys.exit('%s: no original %s in the ROM' % (os.path.join(dp, fn), rel))
            dst = os.path.join(files_out, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            run(os.path.join(ROOT, 'tools', 'msgtool.py'), 'build', os.path.join(dp, fn), tmpl, dst)
            n += 1
    print('%d translated message file(s)' % n)

    rom = os.path.join(a.out, 'itadaki_en.nds')
    run(os.path.join(ROOT, 'tools', 'ndsbuild.py'), a.extract, rom, '--files-dir', files_out)
    run(os.path.join(HERE, 'mkpatch.py'), a.base, rom, os.path.join(a.out, 'itadaki_en.bps'),
        '--ips', os.path.join(a.out, 'itadaki_en.ips'))

if __name__ == '__main__':
    main()
