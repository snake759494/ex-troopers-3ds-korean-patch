"""원본 moflex 비트스트림에 자막만 얹는다(재압축 없음, 음성·타임스탬프 그대로)"""
import sys, os, json, time, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import mofx, mobix, mvsub
def overlay(act):
    o = mvsub.render(list(act)).astype(np.float64); a = o[..., 3]; g = o[..., 0]
    A = np.zeros((3, 240, 400), np.uint8); V = np.zeros((3, 240, 400), np.uint8)
    A[0] = np.minimum(a, 255); V[0] = np.round(16 + 219 * g / 255)
    c = a.reshape(120, 2, 200, 2).mean((1, 3)); A[1:, :120, :200] = np.minimum(c, 255); V[1:, :120, :200] = 128
    return A, V
def run(name, lam=0.4, limit=None, out=None, stat=False):
    subs = [x for x in json.load(open('mv/subs/%s.json' % name, encoding='utf-8')) if x.get('ko', '').strip()]
    it = mofx.frames(open('romfs/movie/%s.moflex' % name, 'rb').read())
    c = mobix.Codec(lam); n = 0; cache = {}; sz = [0, 0, 0]; t0 = time.time()
    for i in it:
        if i[0] != 'frame' or i[1] != 0: continue
        if limit and n >= limit: break
        t = (n // 2 * 2) / 60.0          # 좌우 눈은 같은 자막
        act = tuple(s['ko'] for s in subs if s['s'] <= t < s['e'])[-2:]
        if act and act not in cache: cache[act] = overlay(act)
        a = c.run(i[3], *(cache[act] if act else (None, None)))
        sz[0] += len(i[3]); sz[1] += len(a); sz[2] = max(sz[2], len(a) - len(i[3])); i[3] = a; n += 1
    if out: open(out, 'wb').write(mofx.build(it))
    print('%s frames %d video %.2f -> %.2fMB (x%.3f) maxgrow %d  %.0ffps' % (name, n, sz[0]/1e6, sz[1]/1e6, sz[1]/sz[0], sz[2], n/(time.time()-t0)), flush=True)
if __name__ == '__main__':
    os.makedirs('out_movie2', exist_ok=True)
    for n in sys.argv[1:]: run(n, out='out_movie2/%s.moflex' % n)
