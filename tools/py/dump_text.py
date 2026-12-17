import os, sys, json, hashlib, collections
sys.path.insert(0, 'scripts'); import mtarc, gmd
GMD = 0x242bb29a
uniq = {}; where = collections.defaultdict(list); variants = collections.defaultdict(set)
for root, _, fs in os.walk('romfs'):
    for f in sorted(fs):
        if not f.endswith('.arc'): continue
        p = os.path.join(root, f)
        try: v, es = mtarc.read(p)
        except Exception as ex: print('ERR', p, ex); continue
        for i, e in enumerate(es):
            if e['type'] != GMD: continue
            h = hashlib.md5(e['data']).hexdigest()
            variants[e['name']].add(h)
            where[e['name']].append(p)
            if h not in uniq:
                g = gmd.parse(e['data']); uniq[h] = (e['name'], g)
print('names', len(variants), 'unique', len(uniq))
for n, s in variants.items():
    if len(s) > 1: print('MULTI', n, len(s))
out = {}
for h, (n, g) in uniq.items():
    out[n.split(chr(92))[-1] + ('' if len(variants[n]) == 1 else '@' + h[:6])] = [[k, s] for k, s in zip(g['keys'] + [''] * (len(g['strs']) - len(g['keys'])), g['strs'])]
json.dump(out, open('jp_text.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump({k: sorted(set(v)) for k, v in where.items()}, open('where.json', 'w'), indent=0)
