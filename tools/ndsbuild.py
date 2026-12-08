#!/usr/bin/env python3
"""Reassemble an NDS ROM from the parts produced by ndsextract.py.

Files keep their original FAT position when they still fit; anything that grew
is relocated after the last used byte (header 0x80, which grows with it),
and the FAT, header sizes and CRC are patched.  An ARM9 binary that grew past
its slot pushes what it now covers (the overlay table, overlay and data files)
to the end the same way.  With unmodified inputs the output is byte-identical to the original.

usage: ndsbuild.py <extract_dir> <out.nds> [--arm9 f] [--arm7 f] [--overlay-dir d] [--files-dir d]
"""
import argparse, json, os, struct

def crc16(data, crc=0xFFFF):
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--arm9'); ap.add_argument('--arm7')
    ap.add_argument('--overlay-dir'); ap.add_argument('--files-dir')
    ap.add_argument('--base', help='original ROM used as padding/filler template')
    a = ap.parse_args()
    S = lambda *p: os.path.join(a.src, *p)
    L = json.load(open(S('layout.json')))
    rom = bytearray(open(a.base, 'rb').read()) if a.base else bytearray(b'\xff' * L['rom_size'])
    hdr = bytearray(open(S('header.bin'), 'rb').read())
    rom[:0x4000] = hdr + bytes(0x4000 - len(hdr))

    def put(off, data):
        if off + len(data) > len(rom): rom.extend(b'\xff' * (off + len(data) - len(rom)))
        rom[off:off+len(data)] = data

    arm9 = open(a.arm9 or S('arm9.bin'), 'rb').read()
    arm7 = open(a.arm7 or S('arm7.bin'), 'rb').read()
    arm9_off, arm7_off = struct.unpack_from('<I', hdr, 0x20)[0], struct.unpack_from('<I', hdr, 0x30)[0]
    foot = open(S('arm9_footer.bin'), 'rb').read() if L['arm9_footer'] else b''
    arm9_end = arm9_off + len(arm9) + len(foot)
    fixed = [struct.unpack_from('<I', hdr, o)[0] for o in (0x30, 0x40, 0x48, 0x68)]  # arm7, fnt, fat, banner
    assert all(o <= arm9_off or o >= arm9_end for o in fixed), 'arm9 grew over arm7/fnt/fat/banner'
    put(arm9_off, arm9 + foot); struct.pack_into('<I', hdr, 0x2C, len(arm9))
    assert arm7_off + len(arm7) <= struct.unpack_from('<I', hdr, 0x40)[0], 'arm7 too big'
    put(arm7_off, arm7); struct.pack_into('<I', hdr, 0x3C, len(arm7))

    fat_off = struct.unpack_from('<I', hdr, 0x48)[0]
    used0 = struct.unpack_from('<I', hdr, 0x80)[0]     # end of used data (the rest is 0xFF padding)
    tail = used0
    covered = lambda off: arm9_off <= off < arm9_end
    y9_off = struct.unpack_from('<I', hdr, 0x50)[0]
    if covered(y9_off):
        y9_off = (tail + 0x1FF) & ~0x1FF; tail = y9_off + struct.unpack_from('<I', hdr, 0x54)[0]
        struct.pack_into('<I', hdr, 0x50, y9_off)
    for k in ('y9.bin', 'fnt.bin', 'banner.bin'):
        off = {'y9.bin': y9_off, 'fnt.bin': struct.unpack_from('<I', hdr, 0x40)[0],
               'banner.bin': struct.unpack_from('<I', hdr, 0x68)[0]}[k]
        put(off, open(S(k), 'rb').read())
    files = L['files']
    by_start = sorted(files, key=lambda f: f['start'])
    nxt = {f['id']: (by_start[i+1]['start'] if i + 1 < len(by_start) else L['rom_size']) for i, f in enumerate(by_start)}
    fat = bytearray()
    for f in files:
        p = f['path']
        if p.startswith('overlay/') and a.overlay_dir: path = os.path.join(a.overlay_dir, os.path.basename(p))
        elif p.startswith('files/') and a.files_dir and os.path.exists(os.path.join(a.files_dir, p[6:])): path = os.path.join(a.files_dir, p[6:])
        else: path = S(p)
        data = open(path, 'rb').read()
        start = f['start']
        if start + len(data) > nxt[f['id']] or covered(start):
            start = (tail + 0x1FF) & ~0x1FF; tail = start + len(data)
        put(start, data)
        fat += struct.pack('<2I', start, start + len(data))
    put(fat_off, fat)
    # overlay table: update ram_size for rebuilt overlays
    if a.overlay_dir:
        y9 = bytearray(open(S('y9.bin'), 'rb').read())
        for i, o in enumerate(L['overlays']):
            sz = os.path.getsize(os.path.join(a.overlay_dir, 'overlay_%04d.bin' % o['id']))
            struct.pack_into('<I', y9, i*32 + 8, sz)
        put(y9_off, y9)
    struct.pack_into('<I', hdr, 0x80, max(tail, used0))
    if len(rom) > L['rom_size']:
        cap = 1 << (len(rom) - 1).bit_length(); rom.extend(b'\xff' * (cap - len(rom)))
    struct.pack_into('<H', hdr, 0x15E, crc16(hdr[:0x15E]))
    rom[:0x200] = hdr
    open(a.out, 'wb').write(rom)

if __name__ == '__main__':
    main()
