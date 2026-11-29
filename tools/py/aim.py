# -*- coding: utf-8 -*-
import sys, math, time, numpy as np
tx, ty, steps = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
sys.argv = ['x', '0', '0', '0']
exec(open('scripts/nav.py', encoding='utf-8').read().split('tx, ty =')[0])
import emu
def state():
    r.save_screenshot(P + 'am.png'); a = np.array(Image.open(P + 'am.png').convert('RGB')).astype(int)
    b = a[240:, 0:400]; H, W = b.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
    circ = np.hypot(xx - CX, yy - CY) < 105
    arr = (b[..., 0] < 30) & (b[..., 1] > 80) & (b[..., 1] < 130) & (b[..., 2] > 150) & (b[..., 2] < 215) & circ
    if arr.sum() < 5: return None, None
    ys, xs = np.where(arr); p = np.array([xs.mean(), ys.mean()])
    d = np.hypot(xx - p[0], yy - p[1])
    br = (b.min(2) > 200) & (d > 8) & (d < 40)
    if br.sum() < 10: return p, None
    ys, xs = np.where(br); return p, math.atan2(xs.mean() - p[0], -(ys.mean() - p[1]))
for s in range(steps):
    p, cone = state()
    if p is None or cone is None: r.set_input(buttons=('B',)); time.sleep(0.15); r.set_input(); time.sleep(0.5); print('lost'); continue
    want = math.atan2(tx - p[0], -(ty - p[1])); dist = math.hypot(tx - p[0], ty - p[1])
    if dist < 4: print('arrived'); break
    err = (want - cone + math.pi) % (2 * math.pi) - math.pi
    # steer with stick relative to camera, short bursts
    r.set_input(circle_pad=(int(154 * math.sin(err)), int(154 * math.cos(err)))); time.sleep(min(1.0, 0.08 * dist + 0.2)); r.set_input(); time.sleep(0.25)
    print(s, np.round(p, 1), round(dist, 1), round(math.degrees(err)))
