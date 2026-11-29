import sys, time, math, numpy as np
sys.path.insert(0, 'tools/azahar/azahar-windows-msvc-2127.0.1/scripting')
from AzaharRPC import AzaharRPC
from PIL import Image
r = AzaharRPC(timeout=5); P = 'D:/3ds/EX트루퍼스/_work/_view/'
def dim():
    r.save_screenshot(P + 'ts.png'); a = np.array(Image.open(P + 'ts.png').convert('L')).astype(int)
    return a[300:460, 60:240].mean()
base = dim()
for k in range(16):
    ang = k * math.pi / 8
    for step in (0.12, 0.3):
        r.set_input(circle_pad=(int(154 * math.sin(ang)), int(154 * math.cos(ang)))); time.sleep(step); r.set_input(); time.sleep(0.3)
        r.set_input(buttons=('A',)); time.sleep(0.12); r.set_input(); time.sleep(1.2)
        if dim() < base * 0.7: print('talk', k, step); sys.exit(0)
print('none')
