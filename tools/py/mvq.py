"""원본/재인코딩 영상의 YUV 직접 비교 (자막 영역 제외: 위 160줄)"""
import subprocess, sys, os, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import mvio
W, H = 400, 240; N = W * H * 3 // 2
def yuv(path, n=None):
    c = [mvio.FF, '-v', 'quiet', '-i', path, '-map', '0:v', '-f', 'rawvideo', '-pix_fmt', 'yuv420p'] + (['-frames:v', str(n)] if n else []) + ['-']
    p = subprocess.Popen(c, stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(N)
        if len(b) < N: break
        yield np.frombuffer(b, np.uint8)
    p.wait()
def compare(a, b, n=3000):
    ps = []; bias = []; cu = []
    for x, y in zip(yuv(a, n), yuv(b, n)):
        X = x[:W*160].astype(np.int32); Y = y[:W*160].astype(np.int32)
        mse = ((X - Y) ** 2).mean(); ps.append(10 * np.log10(65025 / max(mse, .01))); bias.append((Y - X).mean())
        cu.append(((x[W*H:W*H+200*80].astype(int) - y[W*H:W*H+200*80]) ** 2).mean())
    ps = np.array(ps)
    return len(ps), ps.mean(), np.percentile(ps, 5), ps[::2].mean(), ps[1::2].mean(), np.mean(bias), 10*np.log10(65025/max(np.mean(cu),.01))
if __name__ == '__main__':
    print('name n  mean p5  eyeA eyeB bias chroma  size(orig/new MB)')
    for m in sys.argv[1:]:
        a, b = 'romfs/movie/%s.moflex' % m, os.environ.get('OUTM','out_movie')+'/%s.moflex' % m
        print(m, *[round(float(v), 2) for v in compare(a, b)], os.path.getsize(a) >> 20, os.path.getsize(b) >> 20, flush=True)
