"""usage: q4.py game.json out.json -- cards monsters put on me with any hit, by monster, against the data's chance"""
import json,sys
from collections import defaultdict
G=json.load(open(sys.argv[1]));O=json.load(open(sys.argv[2]));BM,BS,C,M=G['BM'],G['BS'],G['C'],G['M']
H=defaultdict(int);on=defaultdict(int);L=defaultdict(int)
for who,sk,to,vn,lv,st,c,n in O['H']:
    if who=='k3' and to=='me':
        if st=='land': H[(vn,sk)]+=n
        elif st=='on': on[(vn,sk,str(c))]+=n
for who,sk,to,vn,lv,c,st,was,n in O['L']:
    if who=='k3' and to=='me' and st=='land' and not was: L[(vn,sk,c)]+=n
T=defaultdict(lambda:[0,0,0.,0.]);A=defaultdict(lambda:[0,0,0.])
print('monster skill card(level) from chance: got/hits expected z')
for (vn,sk),n in sorted(H.items(),key=lambda x:(int(x[0][0]),int(x[0][1]))):
    ln=[('skill',b) for b in BS.get(sk,[]) if b[0]==2511 and not b[4]]
    have={b[2] for _,b in ln}
    ln+=[('own',b) for b in BM.get(vn,[]) if b[0]==2511 and b[5]==1 and b[2] not in have]
    for w,b in ln:
        c=str(b[2])
        if c not in C or C[c][1]!=2: continue
        f=n-on[(vn,sk,c)];g=L[(vn,sk,c)];p=min(100,b[1])/100;e=p*f
        x=T[(w,C[c][0],b[1])];x[0]+=g;x[1]+=f;x[2]+=e
        v=(e*(1-p))**.5
        if f>=20 and (e>=4 or g>=4): print('%s %s %s(l%d) %s %d: %d/%d %.1f z%.1f'%(vn,sk,c,C[c][0],w,b[1],g,f,e,(g-e)/v if v else 0),end=' ; ')
print('\nfrom, card level, chance: got/hits expected');print(' '.join('%s-%d-%d:%d/%d(%.0f)'%(*k,x[0],x[1],x[2]) for k,x in sorted(T.items()) if x[1]>=30))
