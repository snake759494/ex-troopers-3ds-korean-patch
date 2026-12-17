"""모든 arc의 모든 GMD 문자열에서 폰트에 없는 글자를 찾는다(빈칸으로 표시되는 문장 검사)"""
import sys,glob,os,collections,re
sys.path.insert(0,'scripts'); import mtarc,gmd,gfd
fonts={};gm=[];gf=[]
for p in glob.glob('romfs/**/*.arc',recursive=True):
    o=p.replace('romfs','out_romfs',1); o2=o if os.path.exists(o) else p
    if open(o2,'rb').read(3)!=b'ARC': continue
    es=mtarc.read(o2)[1]; names={e['name'] for e in es}
    for e in es:
        b=e['name'].split(chr(92))[-1]
        if e['type']==0x2d462600:
            if b.startswith('font'): fonts[b]={x['code'] for x in gfd.parse(e['data'])['ents']}
            if b+'_00_ID' not in {n.split(chr(92))[-1] for n in names}: print('GFD without tex',p,e['name'])
        if e['type']==0x242bb29a: gm.append((os.path.relpath(p,'romfs'),e['name'],gmd.parse(e['data'])['strs'],o2!=p))
print({k:len(v) for k,v in fonts.items()}, 'gmd',len(gm))
for f in ['font00_jpn','font01_jpn','font02_jpn','font03_jpn']:
    print('==',f); tot=0
    for p,n,ss,ch in gm:
        miss=[(i,s,{c for c in re.sub('<[^>]*>','',s) if c>' ' and c!='　' and ord(c) not in fonts[f]}) for i,s in enumerate(ss)]
        miss=[m for m in miss if m[2]]
        if miss and (f=='font00_jpn' or '-a' in sys.argv): print(p,n.split(chr(92))[-1],ch,'%d/%d'%(len(miss),len(ss)),[(m[0],m[1][:30],''.join(m[2])[:20]) for m in miss[:3]])
        tot+=len(miss)
    print('miss total',tot)
