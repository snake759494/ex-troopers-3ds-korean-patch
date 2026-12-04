import sys,json,numpy as np;sys.path.insert(0,'scripts');import mofx,mobix,mvq
# 새 스트림을 ffmpeg로 디코딩한 화면 == 변환기 내부 복원(새 디코더 인스턴스) == 전체 길이
bad=0
for m in sys.argv[1:]:
    f='out_movie2/%s.moflex'%m
    A=mofx.frames(open(f,'rb').read()); B=mofx.frames(open('romfs/movie/%s.moflex'%m,'rb').read())
    au=lambda X:[i[1:] for i in X if i[0]=='frame' and i[1]==1]; ti=lambda X:[(i[1],i[2]) for i in X if i[0]=='frame']
    fr=[i[3] for i in A if i[0]=='frame' and i[1]==0]; c=mobix.Codec(); n=0; e=0
    for p,y in zip(fr,mvq.yuv(f)):
        c.run(p); o=c.O[c.cur_done]; n+=1
        e+=not((o[0].ravel()==y[:96000]).all() and (o[1,:120,:200].ravel()==y[96000:120000]).all())
    print(m,'frames',n,len(fr),'decode mismatch',e,'audio identical',au(A)==au(B),'timestamps identical',ti(A)==ti(B),flush=True)
