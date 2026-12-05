#!/usr/bin/env python3
"""Decompressors for the DS BIOS compression formats (LZ10, LZ11, Huffman, RLE).

usage: ndscomp.py d <in> <out>
"""
import struct, sys

def lz10(d):
    size = struct.unpack_from('<I', d, 0)[0] >> 8; o = bytearray(); p = 4
    while len(o) < size:
        flags = d[p]; p += 1
        for b in range(8):
            if len(o) >= size: break
            if flags & (0x80 >> b):
                x = d[p] << 8 | d[p + 1]; p += 2
                n, disp = (x >> 12) + 3, (x & 0xFFF) + 1
                for _ in range(n): o.append(o[-disp])
            else:
                o.append(d[p]); p += 1
    return bytes(o)

def lz11(d):
    size = struct.unpack_from('<I', d, 0)[0] >> 8; o = bytearray(); p = 4
    while len(o) < size:
        flags = d[p]; p += 1
        for b in range(8):
            if len(o) >= size: break
            if flags & (0x80 >> b):
                t = d[p] >> 4
                if t == 0:
                    n = ((d[p] & 15) << 4 | d[p + 1] >> 4) + 0x11; disp = ((d[p + 1] & 15) << 8 | d[p + 2]) + 1; p += 3
                elif t == 1:
                    n = ((d[p] & 15) << 12 | d[p + 1] << 4 | d[p + 2] >> 4) + 0x111; disp = ((d[p + 2] & 15) << 8 | d[p + 3]) + 1; p += 4
                else:
                    n = t + 1; disp = ((d[p] & 15) << 8 | d[p + 1]) + 1; p += 2
                for _ in range(n): o.append(o[-disp])
            else:
                o.append(d[p]); p += 1
    return bytes(o)

def huff(d):
    hdr = struct.unpack_from('<I', d, 0)[0]
    bits, size = hdr & 15, hdr >> 8
    tsize = (d[4] + 1) * 2
    tree = 5  # root node offset
    p = 4 + tsize
    out = bytearray(); cur = 0; nbits = 0
    node = tree
    while len(out) < size:
        word = struct.unpack_from('<I', d, p)[0]; p += 4
        for i in range(32):
            bit = (word >> (31 - i)) & 1
            off = d[node] & 0x3F
            nxt = (node & ~1) + off * 2 + 2 + bit
            leaf = d[node] & (0x80 if bit == 0 else 0x40)
            if leaf:
                cur |= d[nxt] << nbits; nbits += bits
                node = tree
                if nbits == 8:
                    out.append(cur); cur = 0; nbits = 0
                    if len(out) >= size: break
            else:
                node = nxt
    return bytes(out)

def rle(d):
    size = struct.unpack_from('<I', d, 0)[0] >> 8; o = bytearray(); p = 4
    while len(o) < size:
        f = d[p]; p += 1
        if f & 0x80:
            o += bytes([d[p]]) * ((f & 0x7F) + 3); p += 1
        else:
            n = (f & 0x7F) + 1; o += d[p:p + n]; p += n
    return bytes(o[:size])

def decompress(d):
    return {0x10: lz10, 0x11: lz11, 0x24: huff, 0x28: huff, 0x30: rle}[d[0]](d)

if __name__ == '__main__':
    if sys.argv[1] == 'd':
        open(sys.argv[3], 'wb').write(decompress(open(sys.argv[2], 'rb').read()))
