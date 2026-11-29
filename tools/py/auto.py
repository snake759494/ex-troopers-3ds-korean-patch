import sys, time, math, io, numpy as np
sys.path.insert(0, 'tools/azahar/azahar-windows-msvc-2127.0.1/scripting')
from AzaharRPC import AzaharRPC
from PIL import Image
r = AzaharRPC(timeout=5)
CX, CY = 113, 128
P = 'D:/3ds/EX트루퍼스/_work/_view/'
def shot(name='auto'):
    r.save_screenshot(P + name + '.png'); return np.array(Image.open(P + name + '.png').convert('RGB')).astype(int)
def analyze(a):
    b = a[240:, 40:360]
    H, W = b.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot(xx - CX, yy - CY)
    btn = np.hypot(xx - 22, yy - 218) < 28
    blue = (b[..., 2] > 160) & (b[..., 1] > 120) & (b[..., 0] < 110) & (b[..., 2] - b[..., 0] > 80) & (d > 14) & (d < 108) & ~btn
    bright = (b.min(2) > 200) & (d > 8) & (d < 45)
    red = (b[..., 0] > 150) & (b[..., 1] < 60) & (b[..., 2] < 60) & (d < 108)
    en = None
    if red.sum() > 2:
        ys, xs = np.where(red); dd = np.hypot(xs - CX, ys - CY); k = dd.argmin()
        en = math.atan2(xs[k] - CX, -(ys[k] - CY))
    mk = cone = None
    if blue.sum() > 8:
        ys, xs = np.where(blue); mk = math.atan2(xs.mean() - CX, -(ys.mean() - CY))
    if bright.sum() > 20:
        ys, xs = np.where(bright); cone = math.atan2(xs.mean() - CX, -(ys.mean() - CY))
    return (en if en is not None else mk), cone, en is not None
steps = int(sys.argv[1]); dur = float(sys.argv[2]) if len(sys.argv) > 2 else 0.8
for i in range(steps):
    a = shot()
    if i % 40 == 39: r.save_state(9)
    if i % 6 == 0: Image.fromarray(a.astype(np.uint8)).save(P + 'run%03d.png' % (i // 6))
    mk, cone, fight = analyze(a)
    if mk is None or cone is None:
        r.set_input(buttons=('A',)); time.sleep(0.15); r.set_input(); time.sleep(0.3)
        r.set_input(buttons=('Y',), circle_pad=(0, 154)); time.sleep(dur * 0.5); r.set_input()
        print(i, 'nomark'); continue
    rel = mk - cone
    cx, cy = int(154 * math.sin(rel)), int(154 * math.cos(rel))
    if fight:
        for _ in range(int(dur / 0.25)):
            r.set_input(buttons=('Y',), circle_pad=(cx // 3, cy // 3)); time.sleep(0.15); r.set_input(circle_pad=(cx // 3, cy // 3)); time.sleep(0.1)
    else:
        r.set_input(circle_pad=(cx, cy)); time.sleep(dur)
    r.set_input(buttons=('A', 'Y', 'L'), circle_pad=(cx, cy)); time.sleep(0.15)
    r.set_input(); time.sleep(0.05)
    print(i, round(math.degrees(mk)), round(math.degrees(cone)))
