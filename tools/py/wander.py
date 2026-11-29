import sys, time, random, numpy as np
sys.path.insert(0, 'tools/azahar/azahar-windows-msvc-2127.0.1/scripting')
from AzaharRPC import AzaharRPC
from PIL import Image
r = AzaharRPC(timeout=5); P = 'D:/3ds/EX트루퍼스/_work/_view/'
random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
prev = None; ang = 0; n = 0
for i in range(int(sys.argv[1])):
    r.save_screenshot(P + 'wd.png'); a = np.array(Image.open(P + 'wd.png').convert('L')).astype(int)
    top = a[:200]
    if prev is not None and np.abs(top - prev).mean() < 6: ang = random.choice([-1, 1]) * random.uniform(0.6, 2.2)
    prev = top
    import math
    cx, cy = int(154 * math.sin(ang)), int(154 * math.cos(ang))
    r.set_input(circle_pad=(cx, cy)); time.sleep(0.7)
    r.set_input(buttons=('A',)); time.sleep(0.12); r.set_input(); time.sleep(0.3)
    ang *= 0.5
    if i % 50 == 49: r.save_state(2)
    if i % 5 == 0: Image.open(P + 'wd.png').save(P + 'wd%03d.png' % n); n += 1
