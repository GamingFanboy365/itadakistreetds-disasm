#!/usr/bin/env python3
"""Write the English title into the ROM's banner (the DS menu's text).

usage: banner.py <rom>

The banner (header word 0x68) holds the title in six languages, 0x100 bytes
of UTF-16 each from banner + 0x240 (Japanese, English, French, German,
Italian, Spanish); the Japanese ROM has いただきストリートDS / SQUARE ENIX in
all six.  Each slot gets TITLE, and the CRC-16 at banner + 2 (over banner +
0x20 .. + 0x840, the version 1 banner) is recomputed.  The icon stays.
"""
import struct, sys

TITLE = 'Fortune Street DS\nSQUARE ENIX'

def crc16(data):
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return crc

def main():
    path = sys.argv[1]
    rom = bytearray(open(path, 'rb').read())
    b = struct.unpack_from('<I', rom, 0x68)[0]
    version = struct.unpack_from('<H', rom, b)[0]
    if version != 1: sys.exit('banner.py: banner version %d, expected 1' % version)
    if crc16(rom[b + 0x20:b + 0x840]) != struct.unpack_from('<H', rom, b + 2)[0]:
        sys.exit('banner.py: the banner CRC does not match before the change')
    text = TITLE.encode('utf-16le')
    assert len(text) < 0x100
    for i in range(6):
        o = b + 0x240 + i * 0x100
        rom[o:o + 0x100] = text + bytes(0x100 - len(text))
    struct.pack_into('<H', rom, b + 2, crc16(rom[b + 0x20:b + 0x840]))
    open(path, 'wb').write(rom)

if __name__ == '__main__':
    main()
