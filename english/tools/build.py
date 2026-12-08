#!/usr/bin/env python3
"""Build the English ROM and its patches on top of the Japanese build.

usage: build.py [--extract build/extract] [--base build/itadaki.nds] [--out build/english]

Steps:
  0. textcheck.py checks every translated line against its window's width
     (english/text/limits.cfg) and stops the build on a problem;
  1. every english/text/<path>.txt (a msgtool.py script, <path> as under the
     ROM's files/ directory, e.g. english/text/msg/GameSysMsg.txt) is built
     against the original <path>.itms into <out>/files/<path>.itms, with the
     ASCII spellings of english/font/charmap_en.txt (space, ! ? , . and so on)
     added to the character map;
  2. every edited PNG under english/graphics/ (exported with tools/gfxedit.py,
     its .png.json sidecar next to it) is imported into the file it came
     from: export-sheet PNGs first (whole .icg / .knch tile sets), then
     export-map PNGs (.icg + .isc), in path order.  Several PNGs of one tile
     set build on each other: each starts from the result of the one before,
     so tiles added for one map stay for the next;
  2b. labels.py rebuilds the menu labels drawn as sprites (ツアーモード and
     the rest: english/graphics/labels.cfg) from english/graphics/labelfont.txt;
  2c. bglabels.py redraws the words in background tile sets and their maps
     (the board's stock, trade and auction panels: english/graphics/bglabels.cfg);
  2d. textures.py redraws the words in 3D textures (the COM banners, the link
     lobby's sign, the board squares: english/graphics/textures.cfg);
  3. font12.py draws english/font/latin12.txt (the Latin letters, digits and
     punctuation of the 12-pixel message font) into a copy of the ARM9
     binary -> <out>/arm9.bin; font10.py then draws english/font/latin10.txt
     into the 10x10 sprite font of that copy and adds english/hacks/vwf10.s,
     which gives that font variable widths; hacks.py links the hacks that
     live in the boot-loaded block (vwf10_measure.s, strptr.s, panels.s) ->
     <out>/resident.bin and writes their branches into that ARM9 binary
     and into copies of the overlays they change -> <out>/overlay/;
  3b. strings.py writes the inserted words of english/text/strings/ (square
     names, buildings and the like, UTF-16 strings in the ARM9 binary and the
     overlays) into that ARM9 binary and the overlays (those copies, else
     the original) -> <out>/overlay/; longer ones move to a block the ARM9 binary loads at
     boot (see strings.py), after resident.bin;
  4. ndsbuild.py packs the ROM from the extracted parts with those files
     -> <out>/itadaki_en.nds (files that grew move after the last used byte);
     banner.py writes the English title into its banner (the DS menu);
  5. mkpatch.py writes <out>/itadaki_en.bps (and .ips when IPS can express it)
     against the matching Japanese ROM.

asm/, config/ and the Japanese build are never modified.
"""
import argparse, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENG = os.path.dirname(HERE)
ROOT = os.path.dirname(ENG)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import gfxedit  # noqa: E402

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
    run(os.path.join(HERE, 'textcheck.py'), '--extract', a.extract)   # stops the build on a line too wide
    n = 0
    for dp, _, fns in os.walk(text_dir):
        if os.path.relpath(dp, text_dir).split(os.sep)[0] == 'strings': continue   # strings.py's
        for fn in sorted(fns):
            if not fn.endswith('.txt'): continue
            rel = os.path.relpath(os.path.join(dp, fn), text_dir)[:-4] + '.itms'
            tmpl = os.path.join(a.extract, 'files', rel)
            if not os.path.exists(tmpl):
                sys.exit('%s: no original %s in the ROM' % (os.path.join(dp, fn), rel))
            dst = os.path.join(files_out, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            run(os.path.join(ROOT, 'tools', 'msgtool.py'), 'build', os.path.join(dp, fn), tmpl, dst,
                '--alias', os.path.join(ENG, 'font', 'charmap_en.txt'))
            n += 1
    print('%d translated message file(s)' % n)
    graphics(os.path.join(a.extract, 'files'), files_out)
    run(os.path.join(HERE, 'labels.py'), os.path.join(a.extract, 'files'), files_out)   # sprite menu labels
    run(os.path.join(HERE, 'bglabels.py'), os.path.join(a.extract, 'files'), files_out) # words in BG tile sets
    run(os.path.join(HERE, 'textures.py'), os.path.join(a.extract, 'files'), files_out) # words in 3D textures

    arm9 = os.path.join(a.out, 'arm9.bin')
    run(os.path.join(HERE, 'font12.py'), os.path.join(a.extract, 'arm9.bin'), arm9)
    res = os.path.join(a.out, 'resident.bin')
    run(os.path.join(HERE, 'font10.py'), arm9, arm9)
    ovl = os.path.join(a.out, 'overlay')
    shutil.rmtree(ovl, ignore_errors=True)
    run(os.path.join(HERE, 'hacks.py'), arm9, arm9, res, '--overlays', os.path.join(a.extract, 'overlay'), ovl,
        '--layout', os.path.join(a.extract, 'layout.json'))
    run(os.path.join(HERE, 'strings.py'), 'apply', a.extract, arm9, arm9, ovl, '--resident', res, '--overlays', ovl)

    rom = os.path.join(a.out, 'itadaki_en.nds')
    run(os.path.join(ROOT, 'tools', 'ndsbuild.py'), a.extract, rom, '--files-dir', files_out, '--arm9', arm9,
        '--overlay-dir', ovl)
    run(os.path.join(HERE, 'banner.py'), rom)   # the DS menu's title
    run(os.path.join(HERE, 'mkpatch.py'), a.base, rom, os.path.join(a.out, 'itadaki_en.bps'),
        '--ips', os.path.join(a.out, 'itadaki_en.ips'))

def graphics(rom_files, files_out):
    gdir = os.path.join(ENG, 'graphics')
    pngs = []
    for dp, _, fns in os.walk(gdir):
        pngs += [os.path.join(dp, f) for f in fns if f.endswith('.png')]
    jobs = []
    for png in sorted(pngs):
        side = png + '.json'
        if not os.path.exists(side):
            sys.exit('%s: no %s next to it (export it with tools/gfxedit.py)' % (png, os.path.basename(side)))
        m = json.load(open(side))
        if 'rom' not in m:
            sys.exit('%s: the sidecar has no ROM paths; export it again from build/extract/files' % side)
        jobs.append((0 if m['kind'] == 'sheet' else 1, png, m))
    def current(rel):
        """the file as edited so far in this build, else the original"""
        p = os.path.join(files_out, rel)
        return p if os.path.exists(p) else os.path.join(rom_files, rel)
    def target(rel):
        p = os.path.join(files_out, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        return p
    sheets = set()
    for _, png, m in sorted(jobs, key=lambda j: j[:2]):
        rel = os.path.relpath(png, ENG)
        if m['kind'] == 'sheet':
            t = m['rom']['icg']
            if t in sheets:
                sys.exit('%s: a second sheet PNG for %s' % (rel, t))
            sheets.add(t)
            print('%s -> %s' % (rel, t))
            gfxedit.import_sheet(None, png, target(t))
        elif m['kind'] == 'map':
            ti, tm = m['rom']['icg'], m['rom']['isc']
            src_icg, src_isc = current(ti), current(tm)
            print('%s -> %s, %s: ' % (rel, ti, tm), end='')
            gfxedit.import_map(None, png, target(ti), target(tm), src_icg=src_icg, src_isc=src_isc)
        else:
            sys.exit('%s: unknown kind %r' % (rel, m['kind']))
    print('%d edited graphic(s)' % len(jobs))

if __name__ == '__main__':
    main()
