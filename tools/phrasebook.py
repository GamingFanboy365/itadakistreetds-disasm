#!/usr/bin/env python3
"""Write a Japanese-English phrase book from your own ROM's messages.

usage: phrasebook.py <extract_dir>/files <out_dir>     (make phrasebook)

One Markdown page per message file, each message beside the English patch's
translation of it (english/text/msg/).  The pages hold the game's script, so
they belong in build/, which is git-ignored: do not commit them.

Placeholders for a name or a number are written ○○ and ○, as in
wiki/learn_japanese/.  Message numbers are those of tools/msgtool.py.
"""
import os, re, sys
import msgtool

ROOT = msgtool.ROOT
ENGLISH = os.path.join(ROOT, 'english', 'text', 'msg')

# Control codes that insert a name (docs/formats/itms.md); the others insert a
# number, except those that insert nothing.
NAMES = {'0C', '0D', '0F', '10', '24', '2D', '39', '41', '43', '44', '45', '47'}
SILENT = {'3A', '3B', '3C', '3D', '48', '4A'}
WIFI = [('[315][316][317][318][319][31A]', 'Wi-Fiコネクション'), ('[315][316][317]', 'Wi-Fi')]

def slot(m):
    return '' if m.group(1) in SILENT else '○○' if m.group(1) in NAMES else '○'

def clean(text, sep):
    """One table cell from a message's script text; sep replaces line breaks."""
    text = text.replace('{01}\n', '\n').replace('{01}', '\n')
    text = text.replace('[14B]', ' ').replace('[16E]', '')    # half-width space, 2-pixel spacer
    for glyphs, word in WIFI: text = text.replace(glyphs, word)
    text = re.sub(r'\{([0-9A-F]{2})(:[0-9A-F]{4})?\}', slot, text)
    lines = [l.strip(' \u3000') for l in text.split('\n')]
    return sep.join(l for l in lines if l).replace('|', '\\|')

def page(name, japanese, english):
    rows = []
    for n in sorted(japanese):
        jp = clean(japanese[n], '<br>')
        if jp:
            rows.append('| %d | %s | %s |' % (n, jp, clean(english.get(n, ''), ' ')))
    head = ['# %s' % name, '', '[Index](README.md)', '', '| No. | Japanese | English |', '|---|---|---|']
    return '\n'.join(head + rows) + '\n', len(rows)

def main(files, out):
    cm = msgtool.load_charmap()
    base = os.path.join(files, 'msg')
    index, total = [], 0
    os.makedirs(out, exist_ok=True)
    for dp, dn, fns in sorted(os.walk(base)):
        for f in sorted(fns):
            if not f.endswith('.itms'): continue
            path = os.path.join(dp, f)
            msgs = msgtool.parse(open(path, 'rb').read())
            japanese = {n: msgtool.decode(m, cm) for n, m in enumerate(msgs)}
            en = os.path.join(ENGLISH, os.path.relpath(path, base)[:-5] + '.txt')
            english = msgtool.read_script(en) if os.path.exists(en) else {}
            text, n = page(f[:-5], japanese, english)
            open(os.path.join(out, f[:-5] + '.md'), 'w', encoding='utf-8').write(text)
            index.append('- [%s](%s.md): %d messages' % (f[:-5], f[:-5], n)); total += n
    if not index: sys.exit('no .itms files under %s (run make extract first)' % base)
    open(os.path.join(out, 'README.md'), 'w', encoding='utf-8').write(
        '# Itadaki Street DS phrase book\n\n%d messages, made from your own ROM. '
        'For your own use: please do not publish it.\n\n%s\n' % (total, '\n'.join(index)))
    print('%d messages in %d pages: %s' % (total, len(index), out))

if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
