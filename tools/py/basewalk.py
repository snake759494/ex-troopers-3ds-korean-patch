import sys, time, math, numpy as np
sys.path.insert(0, 'scripts'); sys.path.insert(0, 'tools/azahar/azahar-windows-msvc-2127.0.1/scripting')
from AzaharRPC import AzaharRPC
from PIL import Image
r = AzaharRPC(timeout=5); P = 'D:/3ds/EX트루퍼스/_work/_view/'
CX, CY = 115, 133
def shot():
    r.save_screenshot(P + 'bw.png'); return np.array(Image.open(P + 'bw.png').convert('RGB')).astype(int)
for i in range(int(sys.argv[1])):
    a = shot(); b = a[240:, 0:400]
    H, W = b.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx - CX, yy - CY)
    circ = d < 105
    bright = (b.min(2) > 200) & circ & (xx > 20)
    if bright.sum() >= 10:
        ys, xs = np.where(bright); c = np.array([xs.mean(), ys.mean()])
        v = np.stack([xs, ys], 1) - c; u, sv, vt = np.linalg.svd(v, full_matrices=False); ax = vt[0]
        proj = v @ ax
        if (proj > 0).sum() > (proj < 0).sum(): ax = -ax; proj = -proj
        apex = c + ax * proj.max(); px, py = apex
        fwd = -ax
    else: px, py = CX, CY
    d = np.hypot(xx - px, yy - py)
    red = (b[..., 0] > 190) & (b[..., 1] < 70) & (b[..., 2] < 70) & circ & (d > 4)
    # dialog? (top box) -> press A
    if red.sum() < 3 or bright.sum() < 10:
        r.set_input(buttons=('A',)); time.sleep(0.15); r.set_input(); time.sleep(0.6); print(i, 'A'); continue
    ys, xs = np.where(red); k = np.hypot(xs - px, ys - py).argmin()
    tx, ty = xs[k], ys[k]
    cone = math.atan2(fwd[0], -fwd[1])
    mk = math.atan2(tx - px, -(ty - py)); rel = mk - cone
    dist = math.hypot(tx - px, ty - py)
    r.set_input(circle_pad=(int(154 * math.sin(rel)), int(154 * math.cos(rel)))); time.sleep(min(0.8, 0.04 * dist + 0.1)); r.set_input()
    r.set_input(buttons=('A',)); time.sleep(0.15); r.set_input(); time.sleep(0.4)
    print(i, round(dist), round(math.degrees(rel)))
