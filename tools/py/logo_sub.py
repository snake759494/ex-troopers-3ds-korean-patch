"""로고 아래 오른쪽 빈 자리에 자막처럼 한글 제목을 얹는다(원본 로고는 건드리지 않음)"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = 'D:/3ds/EX트루퍼스/'
TEXT = '이엑스 트루퍼스'
# 이름: (로고 bbox x0,y0,x1,y1, 글자색, 외곽선색)
LOGOS = {
 'title_ID_HQ': ((4, 4, 356, 89), (255, 255, 255), (20, 20, 30)),
 'loading_ID': ((9, 86, 313, 154), (200, 200, 190), None),
 'mov_lock_ID': ((47, 84, 357, 156), (175, 175, 165), None),
 'mov_028_ID': ((38, 73, 361, 167), (255, 255, 255), (20, 20, 40)),
}
for n in range(1, 6):
    LOGOS['load_l_ep%02d_ID' % n] = ((141, 191, 317, 237) if n == 3 else (158, 192, 315, 237), (20, 20, 20), (255, 255, 255))
def apply(name, im):
    (x0, y0, x1, y1), fg, ol = LOGOS[name]
    w, h = x1 - x0, y1 - y0
    bx0, bx1 = x0 + 0.62 * w, x0 + 0.885 * w
    by0, by1 = y0 + 0.75 * h, y0 + 0.97 * h
    tw, th = bx1 - bx0, by1 - by0
    if th * 0.82 < 10:  # 아주 작은 글자 → 갈무리
        f = ImageFont.truetype(ROOT + '_work/tools/galmuri/Galmuri9.ttf', 10)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        bb = d.textbbox((0, 0), TEXT, font=f); x = x0 + 0.955 * w - (bb[2] - bb[0]) - bb[0]; y = by0 + (th - (bb[3] - bb[1])) / 2 - bb[1]
        if ol:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1): d.text((x + dx, y + dy), TEXT, font=f, fill=ol + (255,))
        d.text((x, y), TEXT, font=f, fill=fg + (255,))
        im = im.copy(); im.alpha_composite(lay); return im
    S = 8; f = ImageFont.truetype(ROOT + 'NanumSquareNeo-eHv.ttf', 100)
    m = Image.new('L', (1400, 200)); ImageDraw.Draw(m).text((20, 20), TEXT, font=f, fill=255)
    a = np.array(m); ys, xs = np.where(a > 0); ink = Image.fromarray(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    sc = min(th * 0.82 / ink.height, tw / ink.width)
    ow, oh = int(ink.width * sc * S), int(ink.height * sc * S)
    pad = S * 2 if ol else 0
    A = Image.new('L', (ow + 2 * pad, oh + 2 * pad)); A.paste(ink.resize((ow, oh), Image.LANCZOS), (pad, pad))
    lay = Image.new('RGBA', A.size, (0, 0, 0, 0))
    if ol:
        from PIL import ImageFilter
        lay.paste(Image.new('RGBA', A.size, ol + (255,)), (0, 0), A.filter(ImageFilter.MaxFilter(2 * pad + 1)))
    lay.paste(Image.new('RGBA', A.size, fg + (255,)), (0, 0), A)
    lay = lay.resize((max(1, A.size[0] // S), max(1, A.size[1] // S)), Image.LANCZOS)
    x = bx1 - lay.width + pad // S; y = by0 + (th - lay.height) / 2
    im = im.copy(); im.alpha_composite(lay, (int(round(x)), int(round(y))))
    return im
