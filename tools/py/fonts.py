import sys, os, glob
sys.path.insert(0, os.path.dirname(__file__))
from fontbuild import *
FD = 'fontdump/'
def ld(n): return open(glob.glob(FD + n)[0], 'rb').read()
def is_jp(c): return 0x3040 <= c <= 0x30ff or 0x4e00 <= c <= 0x9fff
KS = [bytes([a, b]).decode('cp949') for a in range(0xb0, 0xc9) for b in range(0xa1, 0xff)]
def font00(chars):
    g = ld('font00_jpn_*.gfd'); t = [ld('font00_jpn_00_ID_*.tex'), ld('font00_jpn_01_ID_*.tex')]
    tmpl = dict(bx=0, w=14, h=16, adv=14, e13=0, e14=0, e15=0)
    return build_font(g, t, lambda c: c < 0x7f or chr(c) in '…「」『』【】～♪★☆×→←↑↓・○●◎△▲▽▼□■◇◆※％＋－', chars, ROOT + 'NanumSquareNeo-bRg.ttf',
                      dict(page=(512, 512), pitch=(15, 17), size=13, top=1.2, tmpl=tmpl, maxpages=2))
if __name__ == '__main__':
    gb, texs, imgs = font00(KS[:1900])
    for i, im in enumerate(imgs): Image.fromarray(im).save('s_f00_%d.png' % i)
    Image.fromarray(imgs[0][300:400, 0:250]).resize((1000, 400), Image.NEAREST).save('s_zoom.png')
    print(len(gb), [len(t) for t in texs])

import json, re, collections
ASC = [chr(i) for i in range(0x21, 0x7f)] + list('＜＞《》【】「」『』·×※→⇒―αβγㅋ☆♪↑')
SYM = '…「」『』【】～♪★☆×→←↑↓・○●◎△▲▽▼□■◇◆※'
def hang(s): return [c for c in s if 0xac00 <= ord(c) <= 0xd7a3]
def build_all(tr):
    d = json.load(open('jp_text.json', encoding='utf-8'))
    def ko(f): return [re.sub('<[^>]*>', '', tr.get(s, s)) for _, s in d[f]]
    allko = [re.sub('<[^>]*>', '', v) for v in tr.values()]
    cnt = collections.Counter(c for s in allko for c in s)
    used = sorted(set(c for s in allko for c in s if ord(c) >= 0x80))
    short = collections.Counter(c for s in allko for c in hang(s))
    def topshort(n, extra):
        ex = set(c for f in extra for s in ko(f) for c in hang(s))
        rest = [c for c, _ in short.most_common() if c not in ex]
        return sorted(ex) + rest[:max(0, n - len(ex))]
    R = ROOT + 'NanumSquareNeo-bRg.ttf'; B = ROOT + 'NanumSquareNeo-cBd.ttf'
    nonjp = lambda c: not is_jp(c) and not (0xff00 <= c <= 0xffef)
    raw = [re.sub('<[^>]*>', '', s) for f in d for _, s in d[f] if s not in tr]   # 번역 없이 그대로 나가는 문자열
    used = sorted(set(used) | set(c for s in raw for c in s if ord(c) >= 0x80 and not is_jp(ord(c))))
    talk = lambda f: re.match(r'base_(\d|common)|lpt_talk|credit|clear', f)
    ui = [f for f in d if not talk(f)]                                            # 대사가 아닌 모든 파일(데이터베이스 본문 포함) + 전투 문자열
    uis = [f for f in ui if not re.match(r'[kd]\d{4}|lpt_hud|mail|tutorial|tips', f)]
    out = {}
    # font00
    g = ld('font00_jpn_*.gfd'); t = [ld('font00_jpn_00_ID_*.tex'), ld('font00_jpn_01_ID_*.tex')]
    hset = sorted(set(c for c in used if 0xac00 <= ord(c) <= 0xd7a3))
    oth = [c for c in used if not 0xac00 <= ord(c) <= 0xd7a3]
    keep00 = lambda c: c < 0x7f or chr(c) in SYM or chr(c) in oth
    gb, tx, _ = build_font(g, t, keep00, hset + [c for c in oth if c not in hset], R,
        dict(page=(512, 512), pitch=(15, 17), size=13, top=1.2, gamma=0.75, tmpl=dict(bx=0, w=14, h=16, adv=14, e13=0, e14=0, e15=0), maxpages=4))
    out['font00_jpn'] = dict(gfd=gb, tex=tx)
    # font01 (HUD action)
    g = ld('font01_jpn_*.gfd'); t = [ld('font01_jpn_00_ID_*.tex')]
    gb, tx, _ = build_font(g, t, lambda c: c < 0x7f, topshort(1015, ui) + ASC, R,
        dict(page=(512, 512), pitch=(14, 16), size=13, top=1.8, gamma=0.75, tmpl=dict(bx=0, w=14, h=16, adv=14, e13=0, e14=0, e15=0), maxpages=1))
    out['font01_jpn'] = dict(gfd=gb, tex=tx)
    # font02 (big headers)
    g = ld('font02_jpn_*.gfd'); t = [ld('font02_jpn_00_ID_*.tex')]
    gb, tx, _ = build_font(g, t, lambda c: c < 0x7f or nonjp(c), topshort(945, uis) + ASC, B,
        dict(page=(512, 512), pitch=(40, 50), size=36, top=7, tmpl=dict(bx=0, w=40, h=50, adv=40, e13=0, e14=0, e15=0), maxpages=9))
    out['font02_jpn'] = dict(gfd=gb, tex=tx)
    # font03 (cut-in, names)
    g = ld('font03_jpn_*.gfd'); t = [ld('font03_jpn_00_ID_*.tex')]
    gb, tx, _ = build_font(g, t, lambda c: c < 0x7f or nonjp(c), topshort(1230, ['enemy_name_jpn', 'area_name_jpn', 'cutin_msg_jpn', 'char_name_jpn']) + ASC, B,
        dict(page=(512, 512), pitch=(31, 36), size=28, top=3.5, tmpl=dict(bx=0, w=31, h=36, adv=31, e13=0, e14=0, e15=0), maxpages=8))
    out['font03_jpn'] = dict(gfd=gb, tex=tx)
    # credit
    g = ld('font_credit_jpn_*.gfd'); t = [ld('font_credit_jpn_00_ID_*.tex')]
    cc = sorted(set(c for s in ko('credit_jpn') + ko('clear_jpn') for c in hang(s)))
    cc = cc + sorted(set(c for s in ko('credit_jpn') + ko('clear_jpn') for c in s if not 0xac00 <= ord(c) <= 0xd7a3 and c > ' ')) + ASC
    gb, tx, _ = build_font(g, t, lambda c: c < 0x7f or nonjp(c), cc, R,
        dict(page=(512, 512), pitch=(13, 16), size=12, top=1.5, gamma=0.75, tmpl=dict(bx=0, w=12, h=15, adv=12, e13=0, e14=0, e15=0), maxpages=2))
    out['font_credit_jpn'] = dict(gfd=gb, tex=tx)
    print('ui글자', len(set(c for f in ui for s in ko(f) for c in hang(s))), len(set(c for f in uis for s in ko(f) for c in hang(s))))
    for k, v in out.items(): print(k, 'pages', len(v['tex']))
    return out
