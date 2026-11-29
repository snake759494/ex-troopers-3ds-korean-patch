import os, sys, collections, struct
sys.path.insert(0, 'scripts'); import mtarc
cnt = collections.Counter(); hits = collections.defaultdict(list)
for root, _, fs in os.walk('romfs'):
    for f in fs:
        if not f.endswith('.arc'): continue
        p = os.path.join(root, f)
        d = open(p, 'rb').read(12 + 0x50 * 200)
        n = struct.unpack_from('<H', d, 6)[0]
        for i in range(n):
            o = 12 + i * 0x50
            if o + 0x50 > len(d): break
            th = struct.unpack_from('<I', d, o + 64)[0]
            cnt[th] += 1
            if th in (0x242bb29a, 0x2d462600): hits[p].append(d[o:o+64].split(b'\0')[0].decode())
for k, v in cnt.most_common(): print('%08x %d' % (k, v))
for p, l in sorted(hits.items()): print(p, len(l), l[:3])
