import struct
def parse(d):
    hdr = d[:0x30]
    (ver,) = struct.unpack_from('<I', d, 4)
    vals = struct.unpack_from('<IIIIIIIfffI', d, 8)
    ntex, nch, nl = vals[4], vals[5], vals[10]
    name = d[0x34:0x34+nl]
    o = 0x34 + nl + 1
    ents = []
    for i in range(nch):
        e = d[o+i*16:o+i*16+16]
        code, = struct.unpack_from('<I', e); A, B = struct.unpack_from('<II', e, 4)
        ents.append(dict(code=code, tex=A & 0xff, x=(A >> 8) & 0xfff, y=A >> 20, bx=B & 0xff, w=(B >> 8) & 0xfff, h=B >> 20, adv=e[12], e13=e[13], e14=e[14], e15=e[15]))
    assert o + nch * 16 == len(d)
    return dict(head=d[:o], vals=vals, ents=ents)
def build(g, ents, ntex=None):
    h = bytearray(g['head'])
    struct.pack_into('<I', h, 0x1c, len(ents))
    if ntex is not None: struct.pack_into('<I', h, 0x18, ntex)
    out = bytearray(h)
    for e in sorted(ents, key=lambda e: e['code']):
        out += struct.pack('<III', e['code'], e['tex'] | (e['x'] << 8) | (e['y'] << 20), e['bx'] | (e['w'] << 8) | (e['h'] << 20))
        out += bytes([e['adv'], e['e13'], e['e14'], e['e15']])
    return bytes(out)
