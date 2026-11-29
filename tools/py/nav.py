# -*- coding: utf-8 -*-
import sys, time, math, numpy as np
sys.path.insert(0, 'tools/azahar/azahar-windows-msvc-2127.0.1/scripting')
from AzaharRPC import AzaharRPC
from PIL import Image
r = AzaharRPC(timeout=5); P = 'D:/3ds/EX트루퍼스/_work/_view/'
CX, CY = 155, 135
def radar():
    r.save_screenshot(P + 'nv.png'); a = np.array(Image.open(P + 'nv.png').convert('RGB')).astype(int)
    b = a[240:, 0:400]; H, W = b.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
    circ = np.hypot(xx - CX, yy - CY) < 105
    # player arrow: dark navy (r<40,g<60,b>90) small blob near cone
    pl = (b[..., 0] < 40) & (b[..., 1] < 70) & (b[..., 2] > 100) & (b[..., 2] < 200) & circ
    bright = (b.min(2) > 215) & circ
    red = (b[..., 0] > 190) & (b[..., 1] < 70) & (b[..., 2] < 70) & circ
    pos = None
    arr = (b[..., 0] < 30) & (b[..., 1] > 80) & (b[..., 1] < 130) & (b[..., 2] > 150) & (b[..., 2] < 215) & circ
    if arr.sum() > 5:
        ys, xs = np.where(arr); pos = np.array([xs.mean(), ys.mean()])
    reds = []
    if red.sum():
        ys, xs = np.where(red)
        from scipy import ndimage
        lab, n = ndimage.label(red)
        for k in range(1, n + 1):
            yy2, xx2 = np.where(lab == k)
            if len(yy2) > 3: reds.append((xx2.mean(), yy2.mean() + 6))
    return pos, reds, a
tx, ty = float(sys.argv[1]), float(sys.argv[2]); steps = int(sys.argv[3])
off = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
pos, _, _ = radar()
for i in range(steps):
    if pos is None: print('nopos'); break
    dx, dy = tx - pos[0], ty - pos[1]; dist = math.hypot(dx, dy)
    if dist < 4: print('arrived', pos); break
    want = math.atan2(dx, -dy); cmd = want - off
    r.set_input(circle_pad=(int(154 * math.sin(cmd)), int(154 * math.cos(cmd)))); time.sleep(min(1.5, 0.15 * dist + 0.3)); r.set_input(); time.sleep(0.25)
    np2, _, _ = radar()
    if np2 is not None:
        mv = np2 - pos
        if np.hypot(*mv) > 1.5:
            got = math.atan2(mv[0], -mv[1]); err = (got - cmd + math.pi) % (2 * math.pi) - math.pi
            off = 0.6 * off + 0.4 * err if i else err
        pos = np2
    print(i, np.round(pos, 1), round(dist, 1), round(math.degrees(off)))
print('OFF', off)
