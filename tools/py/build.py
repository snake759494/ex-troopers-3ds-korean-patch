"""한글패치 빌드: romfs(원본) -> out_romfs(수정 arc만)"""
import sys, os, json, glob, re, collections
sys.path.insert(0, os.path.dirname(__file__))
import mtarc, gmd
from concurrent.futures import ProcessPoolExecutor
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(W)
GMD, GFD, TEX = 0x242bb29a, 0x2d462600, 0x241f5deb
FONTS = ['font00_jpn', 'font01_jpn', 'font02_jpn', 'font03_jpn', 'font_credit_jpn']

def load_tr():
    m = {}
    for f in sorted(glob.glob('tr/p*_jp.json')):
        kf = f.replace('_jp.json', '_ko.json')
        if not os.path.exists(kf): continue
        a = json.load(open(f, encoding='utf-8')); b = json.load(open(kf, encoding='utf-8'))
        if len(a) != len(b): print('count mismatch', kf); continue
        for (k, s), t in zip(a, b): m[s] = t
    for f in sorted(glob.glob('tr/fix*.json')):
        m.update(json.load(open(f, encoding='utf-8')))
    return m

def post(t):
    return t.replace('　', ' ')

IMGS = {}
def do_arc(args):
    global IMGS
    p, tr, fontdata, IMGS = args
    v, es = mtarc.read(p)
    changed = False; out = []
    for e in es:
        base = e['name'].split(chr(92))[-1]
        if e['type'] == GMD:
            g = gmd.parse(e['data'])
            ns = [post(tr[s]) if s in tr else s for s in g['strs']]
            if ns != g['strs']:
                e = dict(e, data=gmd.build(g, ns)); changed = True
            out.append(e)
        elif e['type'] == GFD and base in fontdata:
            fd = fontdata[base]
            out.append(dict(e, data=fd['gfd'])); changed = True
        elif e['type'] == TEX and re.match(r'(.*)_(\d\d)_ID$', base) and re.match(r'(.*)_(\d\d)_ID$', base).group(1) in fontdata:
            m = re.match(r'(.*)_(\d\d)_ID$', base); fd = fontdata[m.group(1)]; i = int(m.group(2))
            if i == 0:  # insert all pages here
                for j, t in enumerate(fd['tex']):
                    out.append(dict(e, name=e['name'][:-5] + '%02d_ID' % j, data=t))
                changed = True
        elif e['type'] == TEX and base in IMGS:
            out.append(dict(e, data=IMGS[base])); changed = True
        else:
            out.append(e)
    if changed:
        dst = os.path.join('out_romfs', os.path.relpath(p, 'romfs'))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        mtarc.write(dst, v, out, level=6)
    return p if changed else None

def build_imgs():
    import mttex, numpy as np, pickle, hashlib
    from PIL import Image
    tw = json.load(open('tex_where.json')); out = {}
    os.makedirs('_cache', exist_ok=True)
    import subprocess; subprocess.run([sys.executable, 'scripts/img_render.py'], check=True)
    for f in glob.glob('img/*.png'):
        n = os.path.basename(f)[:-4]
        key = [k for k in tw if k.split(chr(92))[-1] == n][0]
        src = tw[key][0]
        orig = [e for e in mtarc.read(src)[1] if e['name'] == key][0]['data']
        raw = open(f, 'rb').read(); h = hashlib.md5(raw + orig[:20]).hexdigest()
        c = '_cache/' + n + '_' + h[:8] + '.tex'
        if not os.path.exists(c):
            open(c, 'wb').write(mttex.encode(orig, np.array(Image.open(f).convert('RGBA'))))
        out[n] = open(c, 'rb').read()
    print('imgs', len(out))
    return out

def main():
    tr = load_tr(); print('tr entries', len(tr))
    import fonts
    fontdata = fonts.build_all(tr)
    imgs = build_imgs()
    tw = json.load(open('tex_where.json'))
    targets = sorted(set(os.path.normpath(x) for x in [l.split()[0] for l in open('scan.txt', encoding='utf-8') if l.startswith('romfs')] + [p for k, v in tw.items() if k.split(chr(92))[-1] in imgs for p in v]))
    import shutil; shutil.rmtree('out_romfs', ignore_errors=True)
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(do_arc, [(p, tr, fontdata, imgs) for p in targets]))
    print('arcs written', sum(1 for r in res if r))
    import subprocess; subprocess.run([sys.executable, 'scripts/img_render.py', 'loose'], check=True)
if __name__ == '__main__':
    main()
