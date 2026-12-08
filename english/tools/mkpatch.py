#!/usr/bin/env python3
"""Make (and check) a BPS patch, plus an IPS patch when the changes allow one.

usage: mkpatch.py <original.nds> <patched.nds> <out.bps> [--ips out.ips]
       mkpatch.py --apply <original.nds> <patch.bps> <out.nds>

BPS (byuu's format) has no size limit, so it is always written.  IPS uses
3-byte offsets and can only describe changes below 16 MiB (and no growth past
that), so --ips is skipped with a message when the patched ROM needs more.
Every BPS written is applied again in memory and compared before it is saved.
A changed run of 256 bytes or more that is found in the original ROM (a file
the build moved) is copied from there (SourceCopy) instead of stored.
"""
import argparse, os, struct, sys, zlib

# ---------------------------------------------------------------- BPS

def bps_num(n):
    out = bytearray()
    while True:
        x = n & 0x7F; n >>= 7
        if n == 0:
            out.append(0x80 | x); return bytes(out)
        out.append(x); n -= 1

def bps_read_num(p, i):
    data, shift = 0, 1
    while True:
        x = p[i]; i += 1
        data += (x & 0x7F) * shift
        if x & 0x80: return data, i
        shift <<= 7
        data += shift

SOURCE_READ, TARGET_READ, SOURCE_COPY, TARGET_COPY = 0, 1, 2, 3
COPY_MIN = 256      # a run this long found in the original is copied from there

def diff_runs(src, dst, gap=4, block=0x1000):
    """(start, end) ranges of dst that differ from src at the same offset
    (bytes past the end of src count as different); runs closer than `gap`
    equal bytes are merged."""
    runs = []
    n, m = len(dst), len(src)
    pos = 0
    while pos < min(n, m):
        e = min(pos + block, n, m)
        if dst[pos:e] != src[pos:e]:
            i = pos
            while i < e:
                if dst[i] != src[i]:
                    j = i
                    while j < e and dst[j] != src[j]: j += 1
                    if runs and i - runs[-1][1] < gap: runs[-1] = (runs[-1][0], j)
                    else: runs.append((i, j))
                    i = j
                else: i += 1
        pos = e
    if n > m:
        if runs and m - runs[-1][1] < gap: runs[-1] = (runs[-1][0], n)
        else: runs.append((m, n))
    return runs

def bps_make(src, dst, meta=b''):
    out = bytearray(b'BPS1')
    out += bps_num(len(src)) + bps_num(len(dst)) + bps_num(len(meta)) + meta
    def cmd(action, length): out.extend(bps_num(action | ((length - 1) << 2)))
    i = srel = 0
    def literal(s, e):
        if e > s: cmd(TARGET_READ, e - s); out.extend(dst[s:e])
    for s, e in diff_runs(src, dst):
        if s > i: cmd(SOURCE_READ, s - i)
        lit = s
        while s < e:
            # data that moved (a file the build relocated) is copied from the original
            p = src.find(dst[s:s + COPY_MIN]) if e - s >= COPY_MIN else -1
            if p < 0: s += min(COPY_MIN, e - s); continue
            n = COPY_MIN
            while s + n < e and p + n < len(src) and src[p + n] == dst[s + n]: n += 1
            literal(lit, s)
            cmd(SOURCE_COPY, n); d = p - srel
            out.extend(bps_num((abs(d) << 1) | (d < 0))); srel = p + n
            s += n; lit = s
        literal(lit, e); i = e
    if len(dst) > i: cmd(SOURCE_READ, len(dst) - i)
    out += struct.pack('<II', zlib.crc32(src), zlib.crc32(dst))
    out += struct.pack('<I', zlib.crc32(out))
    return bytes(out)

def bps_apply(src, p):
    assert p[:4] == b'BPS1', 'not a BPS patch'
    body_end = len(p) - 12
    assert zlib.crc32(p[:-4]) == struct.unpack_from('<I', p, len(p) - 4)[0], 'patch CRC mismatch'
    s_crc, t_crc = struct.unpack_from('<II', p, body_end)
    assert zlib.crc32(src) == s_crc, 'source CRC mismatch (wrong original ROM?)'
    i = 4
    ssize, i = bps_read_num(p, i); tsize, i = bps_read_num(p, i); msize, i = bps_read_num(p, i)
    assert ssize == len(src), 'source size mismatch'
    i += msize
    out = bytearray()
    srel = trel = 0
    while i < body_end:
        d, i = bps_read_num(p, i)
        act, length = d & 3, (d >> 2) + 1
        if act == SOURCE_READ:
            out += src[len(out):len(out) + length]
        elif act == TARGET_READ:
            out += p[i:i + length]; i += length
        else:
            o, i = bps_read_num(p, i)
            off = -(o >> 1) if o & 1 else (o >> 1)
            if act == SOURCE_COPY:
                srel += off; out += src[srel:srel + length]; srel += length
            else:
                trel += off
                for _ in range(length): out.append(out[trel]); trel += 1
    assert len(out) == tsize and zlib.crc32(out) == t_crc, 'target CRC mismatch'
    return bytes(out)

# ---------------------------------------------------------------- IPS

IPS_LIMIT = 0x1000000

def ips_make(src, dst):
    """IPS patch, or (None, reason) when IPS cannot describe the change."""
    if len(dst) < len(src): return None, 'the patched ROM is smaller'
    out = bytearray(b'PATCH')
    for s, e in diff_runs(src, dst):
        if s == 0x454F46: s -= 1                   # offset would read as "EOF"
        while s < e:
            k = min(e, s + 0xFFFF)
            if s >= IPS_LIMIT: return None, 'changes past 16 MiB'
            out += struct.pack('>I', s)[1:] + struct.pack('>H', k - s) + dst[s:k]
            s = k
    return bytes(out + b'EOF'), None

# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('a'); ap.add_argument('b'); ap.add_argument('c')
    ap.add_argument('--ips')
    a = ap.parse_args()
    if a.apply:
        src, p = open(a.a, 'rb').read(), open(a.b, 'rb').read()
        open(a.c, 'wb').write(bps_apply(src, p)); return
    src, dst = open(a.a, 'rb').read(), open(a.b, 'rb').read()
    p = bps_make(src, dst)
    assert bps_apply(src, p) == dst, 'BPS self-check failed'
    open(a.c, 'wb').write(p)
    print('%s: %d bytes' % (a.c, len(p)))
    if a.ips:
        ip, why = ips_make(src, dst)
        if ip is None:
            if os.path.exists(a.ips): os.remove(a.ips)   # don't leave an older patch behind
            print('%s: skipped (%s; use the BPS patch)' % (a.ips, why))
        else:
            open(a.ips, 'wb').write(ip); print('%s: %d bytes' % (a.ips, len(ip)))

if __name__ == '__main__':
    main()
