# -*- coding: utf-8 -*-
import sys, math, time
tx, ty, steps = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])
dur = float(sys.argv[4]) if len(sys.argv) > 4 else 1.2
sys.argv = ['x', '0', '0', '0']
exec(open('scripts/nav.py', encoding='utf-8').read().split('tx, ty =')[0])
def go(ang, t):
    r.set_input(circle_pad=(int(154 * math.sin(ang)), int(154 * math.cos(ang)))); time.sleep(t); r.set_input(); time.sleep(0.3)
for s in range(steps):
    p, _, _ = radar()
    if p is None: print('nopos'); r.set_input(buttons=('B',)); time.sleep(0.2); r.set_input(); continue
    d0 = math.hypot(tx - p[0], ty - p[1])
    if d0 < 4: print('arrived'); break
    r.save_state(0); time.sleep(1.5)
    best = None
    for k in range(8):
        a = k * math.pi / 4
        r.load_state(0); time.sleep(2.5)
        globals()['r'] = AzaharRPC(timeout=5)
        go(a, dur)
        q, _, _ = radar()
        if q is None: continue
        d = math.hypot(tx - q[0], ty - q[1])
        if best is None or d < best[0]: best = (d, a)
    r.load_state(0); time.sleep(2.5); globals()['r'] = AzaharRPC(timeout=5)
    go(best[1], dur)
    print(s, round(d0, 1), '->', round(best[0], 1), round(math.degrees(best[1])))
