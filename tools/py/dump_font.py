import os, sys, hashlib, collections, struct
sys.path.insert(0, 'scripts'); import mtarc, mttex, bclim
from PIL import Image
GFD, TEX = 0x2d462600, 0x241f5deb
seen = {}; vari = collections.defaultdict(set)
os.makedirs('fontdump', exist_ok=True)
for root, _, fs in os.walk('romfs'):
    for f in sorted(fs):
        if not f.endswith('.arc'): continue
        p = os.path.join(root, f)
        v, es = mtarc.read(p)
        for e in es:
            n = e['name']
            if not (e['type'] == GFD or (e['type'] == TEX and chr(92) + 'font' + chr(92) in n)): continue
            h = hashlib.md5(e['data']).hexdigest(); vari[n].add(h)
            if (n, h) in seen: continue
            seen[(n, h)] = p
            b = n.split(chr(92))[-1] + '_' + h[:4]
            open('fontdump/' + b + ('.gfd' if e['type'] == GFD else '.tex'), 'wb').write(e['data'])
            if e['type'] == TEX:
                i = mttex.info(e['data']); print(b, i)
                if i['fmt'] == 12:
                    im = bclim._etc_decode(e['data'][20:], i['w'], i['h'], True)
                    Image.fromarray(im[..., 3]).save('fontdump/' + b + '.png')
            else:
                print(b, struct.unpack_from('<IIIIIIIfffI', e['data'], 8))
for n, s in vari.items(): print(n, len(s))
