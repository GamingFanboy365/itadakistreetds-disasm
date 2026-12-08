#!/usr/bin/env python3
"""Compute project progress and (optionally) rewrite the README tracker.

usage: progress.py <extract_dir> <asm_dir> [--readme README.md]
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import disasm

# weights of each track towards the overall percentage
WEIGHTS = [
    ('Matching build (ROM rebuilt byte-identical from asm)', 20),
    ('Code/data separation (bytes classified as code or labelled data)', 10),
    ('Functions named / documented', 40),
    ('File formats documented', 15),
    ('Translation tooling milestones', 15),
]
STANDARD_FORMATS = {'nsbmd', 'nsbta', 'nsbca', 'nsbma', 'sdat', 'narc', 'srl'}

def bar(p, n=20):
    k = int(round(p / 100 * n)); return '`' + '█' * k + '░' * (n - k) + '`'

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('asm'); ap.add_argument('--readme')
    a = ap.parse_args()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    mods = disasm.load_modules(a.src)
    # 1. matching build: a module counts once its asm dir exists and the last
    #    build produced identical bytes (build/obj/<mod>.bin)
    match = 0
    for m in mods:
        b = os.path.join(root, 'build', 'obj', m.name + '.bin')
        ref = b''.join(s.data for s in m.sections)
        if os.path.exists(b) and open(b, 'rb').read() == ref: match += 1
    p_match = 100.0 * match / len(mods)
    # 2/3. code coverage and naming from the asm sources
    total = sum(sum(len(s.data) for s in m.sections) for m in mods)
    funcs = named = 0
    code_lines = data_bytes_unlabelled = 0
    func_re = re.compile(r'^\t(arm|thumb)_func_start (\S+)')
    for m in mods:
        d = os.path.join(a.asm, m.name)
        for fn in os.listdir(d):
            if not fn.endswith('.s'): continue
            for line in open(os.path.join(d, fn)):
                mm = func_re.match(line)
                if mm:
                    funcs += 1
                    if not re.match(r'^(ov\d\d_|arm7_)?func_[0-9A-F]{8}$', mm.group(2)): named += 1
    rep = os.path.join(root, 'build', 'disasm_report.json')
    if os.path.exists(rep):
        import json
        r = json.load(open(rep))
        code = sum(v['code_bytes'] for v in r.values())
    else:
        code = 0
    p_code = 100.0 * code / total if total else 0
    p_named = 100.0 * named / funcs if funcs else 0
    # 4. formats
    exts = set()
    for dp, dn, fns in os.walk(os.path.join(a.src, 'files')):
        for f in fns:
            if '.' in f: exts.add(f.rsplit('.', 1)[1].lower())
    custom = sorted(exts - STANDARD_FORMATS)
    documented = [e for e in custom if os.path.exists(os.path.join(root, 'docs', 'formats', e + '.md'))]
    p_fmt = 100.0 * (len(documented) + len(exts & STANDARD_FORMATS)) / len(exts)
    # 5. milestones
    ms = [l.strip() for l in open(os.path.join(root, 'config', 'milestones.txt')) if l.startswith('[')]
    done = sum(1 for l in ms if l.startswith('[x]'))
    p_ms = 100.0 * done / len(ms)
    vals = [p_match, p_code, p_named, p_fmt, p_ms]
    overall = sum(v * w for v, (_, w) in zip(vals, WEIGHTS)) / sum(w for _, w in WEIGHTS)
    details = ['%d / %d modules' % (match, len(mods)),
               '%.1f%% of %d code-module bytes decoded as instructions (rest is data/pools)' % (p_code, total),
               '%d / %d functions' % (named, funcs),
               '%d / %d custom formats (+%d standard Nitro formats)' % (len(documented), len(custom), len(exts & STANDARD_FORMATS)),
               '%d / %d milestones' % (done, len(ms))]
    # code coverage is informational: data is legitimately data, so this track
    # counts as complete once every module builds from asm with code/data split
    lines = ['<!-- progress:start -->',
             '### Overall: **%.1f%%** %s' % (overall, bar(overall)), '',
             '| Track | Weight | Progress | Detail |', '|---|---:|---|---|']
    for (name, w), v, dtl in zip(WEIGHTS, vals, details):
        lines.append('| %s | %d%% | %s %.1f%% | %s |' % (name, w, bar(v, 10), v, dtl))
    # English translation: not part of the disassembly score above
    import msgtool
    total = done_msgs = 0
    for dp, dn, fns in os.walk(os.path.join(a.src, 'files', 'msg')):
        for f in sorted(fns):
            if not f.endswith('.itms'): continue
            msgs = msgtool.parse(open(os.path.join(dp, f), 'rb').read())
            live = [k for k, m in enumerate(msgs) if any(c >= 0x80 for c in m)]
            total += len(live)
            rel = os.path.relpath(os.path.join(dp, f), os.path.join(a.src, 'files'))[:-5] + '.txt'
            tl = os.path.join(root, 'english', 'text', rel)
            if os.path.exists(tl):
                got = msgtool.read_script(tl)
                done_msgs += sum(1 for k in live if k in got)
    p_tl = 100.0 * done_msgs / total if total else 0.0
    lines += ['', '**English translation** (separate from the score above): %s %.1f%% '
              '(%d / %d messages with text, `english/text/`)' % (bar(p_tl, 10), p_tl, done_msgs, total)]
    lines += ['', '_Generated by `make progress` (tools/progress.py)._', '<!-- progress:end -->']
    block = '\n'.join(lines)
    print(block)
    if a.readme:
        t = open(a.readme).read()
        t = re.sub(r'<!-- progress:start -->.*<!-- progress:end -->', lambda _: block, t, flags=re.S)
        open(a.readme, 'w').write(t)

if __name__ == '__main__':
    main()
