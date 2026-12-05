#!/usr/bin/env python3
"""List / extract NARC archives.  usage: narc.py x <file.narc> <outdir>  |  narc.py l <file.narc>"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
import ndscomp

def parse(d):
    if d[:4] != b'NARC': d = ndscomp.decompress(d)
    assert d[:4] == b'NARC'
    p = struct.unpack_from('<H', d, 12)[0]
    blocks = {}
    for _ in range(struct.unpack_from('<H', d, 14)[0]):
        magic, size = d[p:p+4], struct.unpack_from('<I', d, p + 4)[0]
        blocks[magic] = (p, size); p += size
    bp, _ = blocks[b'BTAF']; n = struct.unpack_from('<H', d, bp + 8)[0]
    fat = [struct.unpack_from('<2I', d, bp + 12 + 8 * i) for i in range(n)]
    np_, nsize = blocks[b'BTNF']
    names = {}
    # walk FNT
    def walk(dir_id, prefix):
        e = np_ + 8 + (dir_id & 0xFFF) * 8
        sub, first = struct.unpack_from('<IH', d, e)
        q = np_ + 8 + sub; fid = first
        while q < np_ + nsize:
            t = d[q]; q += 1
            if t == 0: break
            nm = d[q:q + (t & 0x7F)].decode('shift_jis'); q += t & 0x7F
            if t & 0x80:
                sid = struct.unpack_from('<H', d, q)[0]; q += 2; walk(sid, prefix + nm + '/')
            else:
                names[fid] = prefix + nm; fid += 1
    if nsize > 16: walk(0xF000, '')
    ip, _ = blocks[b'GMIF']
    return [(names.get(i, 'file_%04d.bin' % i), d[ip + 8 + s:ip + 8 + e]) for i, (s, e) in enumerate(fat)]

if __name__ == '__main__':
    files = parse(open(sys.argv[2], 'rb').read())
    for i, (n, b) in enumerate(files):
        if sys.argv[1] == 'l': print('%4d %8x %s %s' % (i, len(b), n, b[:4]))
        else:
            p = os.path.join(sys.argv[3], n); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b)
