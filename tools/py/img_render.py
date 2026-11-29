"""img_spec → arc 텍스처는 img/*.png 로, loose 텍스처는 out_romfs 에 직접 기록"""
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(__file__)); import fit, img_spec, mttex, numpy as np
from PIL import Image
idx = json.load(open('_allimg/index.json'))
os.makedirs('img', exist_ok=True)
for f in glob.glob('img/*.png'): os.remove(f)
for k, items in img_spec.S.items():
    im = fit.apply(Image.open('_allimg/%s.png' % k).convert('RGBA'), items)
    e = idx[k]
    if e['src'] == 'arc':
        im.save('img/%s.png' % e['key'].split(chr(92))[-1])
    elif len(sys.argv) > 1:
        raw = open(e['path'], 'rb').read()
        dst = 'out_romfs/' + os.path.relpath(e['path'], 'romfs').replace(os.sep, '/')
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'wb').write(mttex.encode(raw, np.array(im)))
# 기존 수작업 이미지(경고문 등) 유지
import imgpatch
imgpatch.attention(Image.open('_allimg/id__tex__attention_ID.png').convert('RGBA')).save('img/attention_ID.png')
imgpatch.system_alert(Image.open('_allimg/id__tex__system_alert_ID.png').convert('RGBA')).save('img/system_alert_ID.png')
print('rendered', len(img_spec.S))
