"""영상별로 1초(60프레임, 한쪽 눈) 간격 프레임을 시간표기 시트로 만든다"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__)); import mvio
from PIL import Image, ImageDraw
src = sys.argv[1]; name = os.path.basename(src)[:-7]; step = int(sys.argv[2]) if len(sys.argv) > 2 else 60
out = 'mv/sheets/' + name; os.makedirs(out, exist_ok=True)
fr = [(n, f) for n, f in mvio.frames(src, step)]
k = 0
for s in range(0, len(fr), 9):
    c = Image.new('RGB', (1200, 720), (0, 0, 0)); d = ImageDraw.Draw(c)
    for i, (n, f) in enumerate(fr[s:s + 9]):
        x, y = (i % 3) * 400, (i // 3) * 240; c.paste(Image.fromarray(f), (x, y))
        t = n / 60.0; d.rectangle([x, y, x + 64, y + 14], fill=(255, 255, 0)); d.text((x + 2, y + 1), '%6.1fs' % t, fill=(0, 0, 0))
    c.save('%s/%s_%03d.png' % (out, name, k)); k += 1
print(name, len(fr), k)
