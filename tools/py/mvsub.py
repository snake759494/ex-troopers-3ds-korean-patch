"""만화 컷 영상에 한국어 자막을 입혀 moflex 재인코딩"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); import mvenc
from PIL import Image, ImageDraw, ImageFont
FONT = ImageFont.truetype('D:/3ds/EX트루퍼스/NanumSquareNeo-dEb.ttf', 15)
def render(lines):
    """lines: 자막 문자열 목록(최신이 마지막) -> RGBA 400x240"""
    im = Image.new('RGBA', (400, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    rows = []
    for t in lines: rows += t.split('\n')
    rows = rows[-4:]
    lh = 18; y = 236 - lh * len(rows)
    for r in rows:
        w = d.textlength(r, font=FONT); x = (400 - w) / 2
        d.rounded_rectangle([x - 5, y - 1, x + w + 5, y + lh - 1], 4, fill=(0, 0, 0, 150))
        y += lh
    y = 236 - lh * len(rows)
    for r in rows:
        w = d.textlength(r, font=FONT); x = (400 - w) / 2
        d.text((x, y), r, font=FONT, fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0, 255))
        y += lh
    return np.array(im)
def run(name, crf=20):
    subs = json.load(open('mv/subs/%s.json' % name, encoding='utf-8'))
    subs = [s for s in subs if s.get('ko', '').strip()]
    cache = {}
    def fn(n, f):
        t = n / 60.0
        act = tuple(s['ko'] for s in subs if s['s'] <= t < s['e'])[-2:]
        if not act: return f
        if act not in cache: cache[act] = render(list(act))
        o = cache[act]; a = o[..., 3:4].astype(np.float32) / 255
        return (f * (1 - a) + o[..., :3] * a).astype(np.uint8)
    os.makedirs('out_movie', exist_ok=True)
    return mvenc.encode('romfs/movie/%s.moflex' % name, 'out_movie/%s.moflex' % name, fn, crf)
if __name__ == '__main__':
    for n in sys.argv[1:]: print(n, run(n))
