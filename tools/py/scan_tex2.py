import os, sys, struct, collections, json
seen = {}
for root, _, fs in os.walk('romfs/arc'):
    for f in fs:
        if not f.endswith('.arc'): continue
        p = os.path.join(root, f)
        d = open(p, 'rb').read(0x80000); n = struct.unpack_from('<H', d, 6)[0]
        for i in range(n):
            o = 12 + i * 0x50
            nm = d[o:o+64].split(b'\0')[0].decode(); th = struct.unpack_from('<I', d, o+64)[0]
            if th == 0x241f5deb: seen.setdefault(nm, []).append(p)
json.dump(seen, open('tex_all.json', 'w'), indent=0)
c = collections.Counter(chr(92).join(k.split(chr(92))[:2]) for k in seen)
for k, v in c.most_common(60): print(v, k)
