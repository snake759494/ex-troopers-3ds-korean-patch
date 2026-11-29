import os, sys, json, glob, hashlib
sys.path.insert(0, 'scripts'); import mtarc, mttex
from PIL import Image
OUT = '_allimg'; os.makedirs(OUT, exist_ok=True)
d = json.load(open('tex_all.json')); idx = {}
skip = ('model' + chr(92), 'scr' + chr(92), 'id' + chr(92) + 'font')
cache = {}
for k, ps in d.items():
    if k.startswith(skip): continue
    p = ps[0]
    if p not in cache: cache[p] = mtarc.read(p)[1]
    e = [e for e in cache[p] if e['name'] == k][0]
    try: im = Image.fromarray(mttex.decode(e['data'])).convert('RGBA')
    except Exception as ex: print('skip', k, ex); continue
    n = k.replace(chr(92), '__'); im.save(f'{OUT}/{n}.png'); idx[n] = dict(src='arc', key=k, paths=ps)
for f in glob.glob('romfs/_id/_3ds/_cmn/_tex/*/*.tex') + glob.glob('romfs/system/*/*.tex'):
    if '_face' in f: continue
    try: im = Image.fromarray(mttex.decode(open(f, 'rb').read())).convert('RGBA')
    except Exception as ex: print('skip', f, ex); continue
    n = 'loose__' + os.path.relpath(f, 'romfs').replace(os.sep, '__')[:-4]; im.save(f'{OUT}/{n}.png'); idx[n] = dict(src='loose', path=f)
json.dump(idx, open(OUT + '/index.json', 'w'), indent=0); print(len(idx))
