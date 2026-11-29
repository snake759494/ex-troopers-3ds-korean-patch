"""원본 글자 영역을 정밀 측정하고, 지운 뒤 같은 위치/크기로 한글을 다시 그린다.
item 키:
  b   : 대략 영역 (x0,y0,x1,y1) - 측정은 이 안에서 자동
  t   : 한글 (줄바꿈 \n 가능)
  w   : 굵기 R/B/EB/H (기본: 원본 획 두께로 자동)
  c,s : 글자색/외곽선색 강제 (기본: 원본에서 측정)
  a   : 정렬 l/c/r (기본: 원본 잉크 위치 기준 자동)
  keep: 측정에서 제외할 사각형 목록 (아이콘 등)
"""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
ROOT = 'D:/3ds/EX트루퍼스/'
FONTS = {'R': 'NanumSquareNeo-bRg.ttf', 'B': 'NanumSquareNeo-cBd.ttf', 'EB': 'NanumSquareNeo-dEb.ttf', 'H': 'NanumSquareNeo-eHv.ttf'}
GAL = ROOT + '_work/tools/galmuri/'


def measure(a, box, keep=(), pol=None):
    """a: RGBA uint8. 형태학(top-hat/black-hat)으로 배경 그라데이션과 무관하게 글자 마스크 추출"""
    x0, y0, x1, y1 = box
    H0, W0 = a.shape[:2]
    P = 6
    X0, Y0, X1, Y1 = max(0, x0 - P), max(0, y0 - P), min(W0, x1 + P), min(H0, y1 + P)
    big = a[Y0:Y1, X0:X1].astype(np.float32)
    lum = (big[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)) * (big[..., 3] / 255.0)
    h = y1 - y0
    k = max(5, int(h * 0.7) | 1)
    se = cv2.getStructuringElement(cv2.MORPH_RECT, (k, k))
    th = cv2.morphologyEx(lum, cv2.MORPH_TOPHAT, se)      # 밝은 글자
    bh = cv2.morphologyEx(lum, cv2.MORPH_BLACKHAT, se)    # 어두운 글자
    sl = (slice(y0 - Y0, y0 - Y0 + (y1 - y0)), slice(x0 - X0, x0 - X0 + (x1 - x0)))
    th, bh = th[sl], bh[sl]
    if pol is None: pol = 'light' if th.sum() > bh.sum() else 'dark'
    resp = th if pol == 'light' else bh
    thr = max(20.0, float(resp.max()) * 0.25)
    core = resp > thr
    # 외곽선(반대 극성) 포함
    opp = (bh if pol == 'light' else th) > max(25.0, float(resp.max()) * 0.3)
    near = cv2.dilate(core.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2).astype(bool)
    mask = core | (opp & near)
    reg = a[y0:y1, x0:x1].astype(int); rgb = reg[..., :3]
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    Hh, Ww = mask.shape
    for kk in range(1, n):
        cx, cy, cw, ch, ar = st[kk]
        if (cw > 0.9 * Ww and ch <= 3) or (ch > 0.9 * Hh and cw <= 3) or ar < 2: mask[lab == kk] = False
    for kx0, ky0, kx1, ky1 in keep:
        mask[max(0, ky0 - y0):ky1 - y0, max(0, kx0 - x0):kx1 - x0] = False
    core &= mask
    ys, xs = np.where(mask)
    if len(xs) == 0: return None
    bb = (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1)
    ring = mask & ~core
    fg = np.median(rgb[core], 0) if core.any() else np.median(rgb[mask], 0)
    ol = np.median(rgb[ring], 0) if ring.sum() > 0.25 * core.sum() else None
    if ol is not None and np.abs(ol - fg).sum() < 150: ol = None
    bgm = ~cv2.dilate(mask.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    bg = np.median(rgb[bgm], 0) if bgm.any() else np.array([128, 128, 128])
    cys, cxs = np.where(core)
    cb = (x0 + cxs.min(), y0 + cys.min(), x0 + cxs.max() + 1, y0 + cys.max() + 1) if len(cxs) else bb
    m8 = core.astype(np.uint8)
    edge = core & ~cv2.erode(m8, np.ones((3, 3), np.uint8)).astype(bool)
    stroke = core.sum() / max(1, edge.sum()) * 2
    return dict(bbox=bb, cbox=cb, mask=mask, fg=tuple(int(v) for v in fg), ol=None if ol is None else tuple(int(v) for v in ol),
                bg=bg, stroke=stroke, region=box)


def erase(a, m, mode='inpaint'):
    if mode in ('rect', 'vrect'):
        x0, y0, x1, y1 = m.get('erect') or m['region']
        H, W = a.shape[:2]; x0 = max(1, x0); y0 = max(1, y0); x1 = min(W - 1, x1); y1 = min(H - 1, y1)
        f = a.astype(float)
        if mode == 'rect':
            Lc = f[y0:y1, x0 - 1]; Rc = f[y0:y1, x1] if x1 < W - 2 else Lc; t = np.linspace(0, 1, x1 - x0)[None, :, None]
            a[y0:y1, x0:x1] = (Lc[:, None] * (1 - t) + Rc[:, None] * t).astype(np.uint8)
        else:
            Tc = f[y0 - 1, x0:x1]; Bc = f[y1, x0:x1]; t = np.linspace(0, 1, y1 - y0)[:, None, None]
            a[y0:y1, x0:x1] = (Tc[None] * (1 - t) + Bc[None] * t).astype(np.uint8)
        return
    x0, y0, x1, y1 = m['region']
    mk = np.zeros(a.shape[:2], np.uint8)
    mk[y0:y1, x0:x1] = m['mask'].astype(np.uint8)
    mk = cv2.dilate(mk, np.ones((3, 3), np.uint8), iterations=m.get('dil', 2)).astype(bool)
    if mode == 'inpaint':
        m2 = mk.astype(np.uint8) * 255
        a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), m2, 3, cv2.INPAINT_TELEA)
        a[..., 3] = cv2.inpaint(np.ascontiguousarray(a[..., 3]), m2, 3, cv2.INPAINT_TELEA); return
    H, W = mk.shape
    X0, Y0, X1, Y1 = max(0, x0 - 3), max(0, y0 - 3), min(W, x1 + 3), min(H, y1 + 3)
    sub = a[Y0:Y1, X0:X1].astype(float); sm = mk[Y0:Y1, X0:X1]
    # 배경 방향성: 마스크 밖 화소의 가로/세로 변화량 비교
    ok = ~sm
    dh = np.abs(np.diff(sub, axis=1))[ok[:, 1:] & ok[:, :-1]].mean() if (ok[:, 1:] & ok[:, :-1]).any() else 0
    dv = np.abs(np.diff(sub, axis=0))[ok[1:] & ok[:-1]].mean() if (ok[1:] & ok[:-1]).any() else 0
    def fill_rows(arr, msk):
        out = arr.copy()
        for r in range(arr.shape[0]):
            mm = msk[r]
            if mm.any() and (~mm).sum() >= 2:
                xs = np.arange(arr.shape[1])
                for c in range(arr.shape[2]): out[r, mm, c] = np.interp(xs[mm], xs[~mm], arr[r, ~mm, c])
        return out
    if dh <= dv: res = fill_rows(sub, sm)
    else: res = fill_rows(sub.transpose(1, 0, 2), sm.T).transpose(1, 0, 2)
    a[Y0:Y1, X0:X1] = np.clip(res, 0, 255).astype(np.uint8)


def _ink(text, font, S):
    lines = text.split('\n')
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    asc, desc = font.getmetrics()
    lh = asc + desc
    W = int(max(d.textlength(l, font=font) for l in lines)) + 8 * S
    H = lh * len(lines) + 8 * S
    return lines, W, H, lh


def render(text, h_px, w_px, weight, fg, ol, align, stroke_px):
    """잉크 기준으로 정확히 (w_px,h_px) 안에 맞춘 RGBA 이미지"""
    S = 8
    f = ImageFont.truetype(ROOT + FONTS[weight], 100)
    lines = text.split('\n')
    im = Image.new('L', (4000, 160 * len(lines) + 40), 0); d = ImageDraw.Draw(im)
    widths = [d.textlength(l, font=f) for l in lines]
    maxw = max(widths)
    for i, l in enumerate(lines):
        x = 20 + {'l': 0, 'c': (maxw - widths[i]) / 2, 'r': maxw - widths[i]}[align]
        d.text((x, 20 + i * 125), l, font=f, fill=255)
    arr = np.array(im); ys, xs = np.where(arr > 0)
    ink = arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    ih, iw = ink.shape
    # 문장부호(…,.~!?)가 잉크 높이를 늘리지 않도록 한글/영숫자만으로 기준 높이 산출
    core = ''.join(c for c in text if c.isalnum() or c == chr(10))
    if core.strip() and core != text:
        im2 = Image.new('L', (4000, 160 * len(lines) + 40), 0); d2 = ImageDraw.Draw(im2)
        for i, l in enumerate(core.split(chr(10))): d2.text((20, 20 + i * 125), l, font=f, fill=255)
        a2 = np.array(im2); y2 = np.where(a2.max(1) > 0)[0]
        top_off = y2.min() - ys.min(); ch = y2.max() - y2.min() + 1
        sc = h_px / ch
        ih_eff = ih
    else:
        sc = h_px / ih
    tw = iw * sc
    sx = min(1.0, w_px / tw) if w_px else 1.0   # 넓으면 가로 압축
    if sx < 0.72:  # 너무 많이 압축되면 높이도 줄임
        sc *= sx / 0.72; sx = 0.72
    out_w = max(1, round(iw * sc * sx)); out_h = max(1, round(ih * sc))
    alpha = Image.fromarray(ink).resize((out_w * S, out_h * S), Image.LANCZOS)
    pad = int(max(1, stroke_px) * S) if ol else 0
    A = Image.new('L', (out_w * S + 2 * pad, out_h * S + 2 * pad), 0); A.paste(alpha, (pad, pad))
    res = Image.new('RGBA', A.size, (0, 0, 0, 0))
    if ol:
        o = cv2.dilate(np.array(A), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * pad + 1, 2 * pad + 1)))
        res.paste(Image.new('RGBA', A.size, ol + (255,)), (0, 0), Image.fromarray(o))
    res.paste(Image.new('RGBA', A.size, fg + (255,)), (0, 0), A)
    res = res.resize((A.size[0] // S, A.size[1] // S), Image.LANCZOS)
    return res, pad // S, out_w, out_h


def apply(img, items, debug=False):
    a = np.array(img.convert('RGBA')).copy()
    ms = []
    for it in items:
        m = measure(a, it['b'], it.get('keep', ()), it.get('p'))
        ms.append(m)
    orig = a.copy()
    for it, m in zip(items, ms):
        if m:
            m['dil'] = it.get('d', 2); m['erect'] = it.get('e')
            erase(a, m, it.get('m', 'inpaint'))
            if it.get('m') in ('rect', 'vrect'):
                x0, y0, x1, y1 = m['erect'] or m['region']
                diff = np.abs(orig[y0:y1, x0:x1, :3].astype(int) - a[y0:y1, x0:x1, :3].astype(int)).sum(2)
                mk = diff > 60
                n, lab, st, _ = cv2.connectedComponentsWithStats(mk.astype(np.uint8), 8)
                for kk in range(1, n):
                    if st[kk][4] < 3: mk[lab == kk] = False
                ys, xs = np.where(mk)
                if len(xs):
                    m['bbox'] = (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1)
                    sub = orig[y0:y1, x0:x1, :3].astype(int)
                    if 'c' not in it: m['fg'] = tuple(int(v) for v in np.median(sub[mk], 0))
                    m8 = mk.astype(np.uint8); ed = mk & ~cv2.erode(m8, np.ones((3, 3), np.uint8)).astype(bool)
                    m['stroke'] = mk.sum() / max(1, ed.sum()) * 2
    im = Image.fromarray(a)
    for it, m in zip(items, ms):
        if not m or not it.get('t'): continue
        bx0, by0, bx1, by1 = m['bbox']
        if 'tb' in it: bx0, by0, bx1, by1 = it['tb']
        h = by1 - by0; w = bx1 - bx0
        fg = tuple(it['c']) if 'c' in it else m['fg']
        ol = (tuple(it['s']) if it['s'] else None) if 's' in it else m['ol']
        rx0, ry0, rx1, ry1 = m['region']
        al = it.get('a') or ('l' if chr(10) in it['t'] else 'c' if abs((bx0 + bx1) / 2 - (rx0 + rx1) / 2) < 3 and 'tb' not in it else 'l')
        olw = 1 if ol else 0
        weight = it.get('w') or ('H' if m['stroke'] > 3.0 else 'EB' if m['stroke'] > 2.0 else 'B')
        h_in = h - 2 * olw; w_in = w - 2 * olw
        _gf = ImageFont.truetype(GAL + ('Galmuri7.ttf' if h_in <= 7 else 'Galmuri9.ttf' if h_in <= 10 else 'Galmuri11-Bold.ttf'), 8 if h_in <= 7 else 10 if h_in <= 10 else 12)
        if h_in < 11 and chr(10) not in it['t'] and _gf.getlength(it['t']) <= w + 1:
            g = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(g)
            fp, fs = (GAL + 'Galmuri7.ttf', 8) if h_in <= 7 else (GAL + 'Galmuri9.ttf', 10) if h_in <= 10 else (GAL + 'Galmuri11-Bold.ttf', 12)
            f = ImageFont.truetype(fp, fs); tw = d.textlength(it['t'], font=f); bb = d.textbbox((0, 0), it['t'], font=f)
            x = bx0 if al == 'l' else (bx0 + (w - tw) / 2 if al == 'c' else bx1 - tw)
            y = by0 + (h - (bb[3] - bb[1])) / 2 - bb[1]
            if ol:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1): d.text((x + dx, y + dy), it['t'], font=f, fill=ol + (255,))
            d.text((x, y), it['t'], font=f, fill=fg + (255,))
            im.alpha_composite(g); continue
        r, pad, ow, oh = render(it['t'], h_in, w_in, weight, fg, ol, al, olw)
        x = bx0 + olw if al == 'l' else (bx0 + (w - ow) / 2 if al == 'c' else bx1 - olw - ow)
        y = by0 + olw + (h_in - oh) / 2
        im.alpha_composite(r, (int(round(x - pad)), int(round(y - pad))))
    return im
