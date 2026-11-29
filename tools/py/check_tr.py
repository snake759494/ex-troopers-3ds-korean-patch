import json, re, sys, glob
TAG = re.compile(r'<[^>]*>|%[-0-9.]*[sdxf]')
JP = re.compile('[぀-ヿ一-鿿]')
def W(s): return sum(2 if ord(c) > 0x2000 else 1 for c in TAG.sub('', s))
def check(i):
    a = json.load(open('tr/p%02d_jp.json' % i, encoding='utf-8'))
    try: b = json.load(open('tr/p%02d_ko.json' % i, encoding='utf-8'))
    except Exception as e: return ['missing/err %s' % e]
    if len(a) != len(b): return ['count %d != %d' % (len(a), len(b))]
    errs = []
    for (k, s), t in zip(a, b):
        if TAG.findall(s) != TAG.findall(t): errs.append(('tag', k, t))
        if JP.search(t): errs.append(('jp', k, t))
        ls, lt = s.split('\r\n'), t.split('\r\n')
        if len(lt) > len(ls): errs.append(('lines', k, t))
        elif max(W(x) for x in lt) > max(W(x) for x in ls) + 2: errs.append(('width', k, t))
    return errs
if __name__ == '__main__':
    for f in sorted(glob.glob('tr/p*_jp.json')):
        i = int(f[-10:-8]); e = check(i)
        print(i, len(e), e[:3])
