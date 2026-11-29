import struct, zlib, sys, os
def read(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'ARC\0', path
    ver, n = struct.unpack_from('<HH', d, 4)
    base = 8 if ver != 0x10 else 12  # ver 0x10 has 4 pad
    ents = []
    for i in range(n):
        o = 12 + i * 0x50
        name = d[o:o+64].split(b'\0')[0].decode('ascii')
        th, cs, us, off = struct.unpack_from('<IIII', d, o + 64)
        raw = d[off:off+cs]
        size = us & 0x1FFFFFFF
        data = zlib.decompress(raw) if cs != size or raw[:1] == b'\x78' else raw
        ents.append(dict(name=name, type=th, flags=us & ~0x1FFFFFFF, data=data, cs=cs))
    return ver, ents
def write(path, ver, ents, level=9):
    n = len(ents)
    hdr = bytearray(b'ARC\0' + struct.pack('<HHI', ver, n, 0))
    off = 12 + n * 0x50
    off = (off + 0x7FFF) // 0x8000 * 0x8000 if off <= 0x8000 else (off + 0x1F) // 0x20 * 0x20
    body = bytearray(); tbl = bytearray()
    for e in ents:
        c = zlib.compress(e['data'], level)
        nm = e['name'].encode('ascii').ljust(64, b'\0')
        tbl += nm + struct.pack('<IIII', e['type'], len(c), len(e['data']) | e['flags'], off + len(body))
        body += c
    hdr += tbl
    hdr += b'\0' * (off - len(hdr))
    open(path, 'wb').write(bytes(hdr + body))
if __name__ == '__main__':
    v, es = read(sys.argv[1])
    for e in es: print('%08x %08x %7d %s' % (e['type'], e['flags'], len(e['data']), e['name']))
