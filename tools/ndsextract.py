#!/usr/bin/env python3
"""Split an NDS ROM into its components (header, arm9, arm7, overlays, filesystem).

Writes a layout.json describing every region so tools/ndsbuild.py can
reassemble a byte-identical ROM.
"""
import json, os, struct, sys

def u32(b, o): return struct.unpack_from('<I', b, o)[0]
def u16(b, o): return struct.unpack_from('<H', b, o)[0]

def read_fnt(rom, fnt_off):
    """Return {file_id: path} by walking the File Name Table."""
    paths = {}
    def walk(dir_id, prefix):
        ent = fnt_off + (dir_id & 0xFFF) * 8
        sub_off = u32(rom, ent)
        first_id = u16(rom, ent + 4)
        p = fnt_off + sub_off
        fid = first_id
        while True:
            t = rom[p]; p += 1
            if t == 0: break
            ln = t & 0x7F
            name = rom[p:p+ln].decode('shift_jis'); p += ln
            if t & 0x80:
                sub = u16(rom, p); p += 2
                walk(sub, prefix + name + '/')
            else:
                paths[fid] = prefix + name
                fid += 1
    walk(0xF000, '')
    return paths

def main(rom_path, out):
    rom = open(rom_path, 'rb').read()
    os.makedirs(out, exist_ok=True)
    w = lambda name, data: (os.makedirs(os.path.dirname(os.path.join(out, name)) or out, exist_ok=True),
                            open(os.path.join(out, name), 'wb').write(data))
    h = rom[:0x4000]
    arm9_off, arm9_entry, arm9_ram, arm9_size = struct.unpack_from('<4I', h, 0x20)
    arm7_off, arm7_entry, arm7_ram, arm7_size = struct.unpack_from('<4I', h, 0x30)
    fnt_off, fnt_size, fat_off, fat_size = struct.unpack_from('<4I', h, 0x40)
    ov9_off, ov9_size, ov7_off, ov7_size = struct.unpack_from('<4I', h, 0x50)
    banner_off = u32(h, 0x68)
    w('header.bin', rom[:0x200])
    # ARM9 may be followed by the 12-byte nitrocode footer (0xDEC00621)
    arm9 = rom[arm9_off:arm9_off+arm9_size]
    footer = rom[arm9_off+arm9_size:arm9_off+arm9_size+12]
    has_footer = u32(footer, 0) == 0xDEC00621
    w('arm9.bin', arm9)
    if has_footer: w('arm9_footer.bin', footer)
    w('arm7.bin', rom[arm7_off:arm7_off+arm7_size])
    w('y9.bin', rom[ov9_off:ov9_off+ov9_size])
    if ov7_size: w('y7.bin', rom[ov7_off:ov7_off+ov7_size])
    w('fnt.bin', rom[fnt_off:fnt_off+fnt_size])
    w('fat.bin', rom[fat_off:fat_off+fat_size])
    w('banner.bin', rom[banner_off:banner_off+0x840])
    nfiles = fat_size // 8
    fat = [struct.unpack_from('<2I', rom, fat_off + i*8) for i in range(nfiles)]
    names = read_fnt(rom, fnt_off)
    ovt = [struct.unpack_from('<8I', rom, ov9_off + i*32) for i in range(ov9_size // 32)]
    ov_ids = {e[6]: e[0] for e in ovt}
    files = []
    for i, (s, e) in enumerate(fat):
        if i in names: rel = 'files/' + names[i]
        elif i in ov_ids: rel = 'overlay/overlay_%04d.bin' % ov_ids[i]
        else: rel = 'unnamed/file_%04d.bin' % i
        w(rel, rom[s:e])
        files.append({'id': i, 'path': rel, 'start': s, 'end': e})
    layout = {
        'rom_size': len(rom), 'arm9_footer': has_footer,
        'overlays': [dict(zip(['id','ram','ram_size','bss_size','sinit_start','sinit_end','file_id','flags'], e)) for e in ovt],
        'files': files,
    }
    json.dump(layout, open(os.path.join(out, 'layout.json'), 'w'), indent=1)
    print('extracted %d files, %d overlays, arm9 footer=%s' % (nfiles, len(ovt), has_footer))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
