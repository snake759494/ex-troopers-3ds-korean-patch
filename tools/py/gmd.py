import struct
def parse(d):
    assert d[:4] == b'GMD\0'
    nk, ns, kb, sb, nl = struct.unpack_from('<5I', d, 0x14)
    o = 0x28 + nl + 1
    ent_end = o + nk * 8
    keys = d[ent_end:ent_end+kb].split(b'\0')[:nk]
    so = ent_end + kb
    strs = d[so:so+sb].split(b'\0')[:ns]
    assert so + sb == len(d), (so+sb, len(d))
    return dict(head=d[:so], keys=[k.decode() for k in keys], strs=[s.decode('utf-8') for s in strs], so=so)
def build(g, strs):
    b = b''.join(s.encode('utf-8') + b'\0' for s in strs)
    h = bytearray(g['head']); struct.pack_into('<I', h, 0x20, len(b))
    return bytes(h) + b
