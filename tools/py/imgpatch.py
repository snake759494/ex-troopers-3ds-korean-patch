import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFont
ROOT = 'D:/3ds/EX트루퍼스/'
def F(w, s): return ImageFont.truetype(ROOT + {'R': 'NanumSquareNeo-bRg.ttf', 'B': 'NanumSquareNeo-cBd.ttf', 'EB': 'NanumSquareNeo-dEb.ttf', 'H': 'NanumSquareNeo-eHv.ttf'}[w], s)
def ctext(d, cx, y, t, f, fill=(255, 255, 255, 255)):
    bb = d.textbbox((0, 0), t, font=f); d.text((cx - (bb[2] + bb[0]) / 2, y), t, font=f, fill=fill)
def attention(orig):
    im = Image.new('RGBA', orig.size, (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    ctext(d, 200, 22, '주 의', F('EB', 26))
    lines = ['게임 소프트웨어를 권리자의 허락 없이', '인터넷을 통해 배포·전송하는 행위, 또한', '위법한 인터넷 배포임을 알면서 다운로드하는', '행위는 일본 법률로 엄격히 금지되어 있습니다.', '여러분의 이해와 협력을 부탁드립니다.']
    for i, l in enumerate(lines): ctext(d, 200, 72 + i * 31, l, F('B', 17))
    return im
def system_alert(orig):
    S = 4; im = Image.new('RGBA', (orig.width * S, orig.height * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((1 * S, 1 * S), '주의!!', font=F('H', 27 * S), fill=(253, 0, 0, 255), stroke_width=2 * S, stroke_fill=(40, 10, 10, 255))
    return im.resize(orig.size, Image.LANCZOS)

# (tex, rect approx, lines)
COMIC = {
 'hm0001_load_ID': [((262, 25, 399, 125), ['그럼, 나는 먼저', '갈 테니까 브렌도', '서두르는 게 좋아.'])],
 'hm0002_load_ID': [((0, 148, 125, 195), ['...노이?'])],
 'hm0004_load_ID': [((270, 12, 397, 105), ['으음~ 풍기는', '구동 윤활유의', '아로마! 멋져!!'])],
 'hm0005_load_ID': [((250, 20, 392, 135), ['살아남고 싶으면', '죽을 각오로', '따라와라!'])],
 'hm0006_load_ID': [((255, 33, 398, 105), ['좋은 느낌', '터프하고 멋져'])],
 'hm0007_load_ID': [((245, 38, 395, 72), ['...뭐, 됐다'])],
 'hm0008_load_ID': [((240, 20, 398, 80), ['제가', '안내해 드리겠습니다.'])],
 'hm0009_load_ID': [((10, 20, 115, 80), ['제가', '담당입니다'])],
 'hm0010_load_ID': [((30, 25, 110, 62), ['제가']), ((275, 140, 400, 170), ['안내해 드릴게요'])],
 'hm0011_load_ID': [((275, 30, 365, 70), ['좋다!'])],
}
def comic(name, orig):
    a = np.array(orig.convert('RGBA')).copy()
    for (x0, y0, x1, y1), lines in COMIC[name]:
        reg = a[y0:y1, x0:x1, :3].astype(int).sum(2)
        ys, xs = np.where(reg < 420)
        bx0, by0, bx1, by1 = x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1
        light = a[y0:y1, x0:x1][reg > 600][:, :3]
        col = tuple(int(v) for v in np.median(light, 0)) + (255,)
        a[max(0, by0 - 2):by1 + 2, max(0, bx0 - 2):bx1 + 2] = col
        im = Image.fromarray(a); d = ImageDraw.Draw(im)
        n = len(lines); pitch = (by1 - by0) / n if n > 1 else (by1 - by0) * 1.25
        size = int(min(pitch * 0.82, 19))
        while True:
            f = F('EB', size)
            wmax = max(d.textlength(l, font=f) for l in lines)
            if wmax <= max(bx1 - bx0, (x1 - x0) - 4) or size <= 9: break
            size -= 1
        th = size * 1.0
        for i, l in enumerate(lines):
            cy = by0 + pitch * i + (pitch - th) / 2 if n > 1 else (by0 + by1) / 2 - th / 2
            d.text((bx0, cy - 1), l, font=f, fill=(20, 20, 20, 255))
        a = np.array(im)
    return Image.fromarray(a)

def hud_event00(orig):
    a = np.array(orig.convert('RGBA')).copy()
    a[1:21, 40:280] = a[1:21, 5:6]
    S = 4; big = Image.new('RGBA', (320 * S, 22 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(big)
    f = F('EB', 15 * S); t = '적을 요격하라'
    w = d.textlength(t, font=f); d.text((160 * S - w / 2, 2 * S), t, font=f, fill=(255, 255, 255, 255), stroke_width=int(1.5 * S), stroke_fill=(30, 30, 40, 255))
    sm = big.resize((320, 22), Image.LANCZOS)
    im = Image.fromarray(a); im.alpha_composite(sm, (0, 0))
    return im
