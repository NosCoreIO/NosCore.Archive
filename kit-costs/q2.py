"""usage: q2.py game.json out.json -- landings on monsters by monster, with the resistance the data gives them"""
import json,sys
from collections import defaultdict
G=json.load(open(sys.argv[1]));O=json.load(open(sys.argv[2]));S,BS,BM,C,M=G['S'],G['BS'],G['BM'],G['C'],G['M']
KIND={11:None,21:1,31:2,41:3,51:4}
def resist(vn,card):
    k=C[card];s=0
    for b in BM.get(vn,[]):
        t,sub=b[0]//100,b[0]%100
        if t==45 and k[0]<=b[1]:
            kd={1:None,2:0,3:1,4:2,5:3}.get(sub//10)
            if kd is None or kd==k[2]: s+=b[2] if sub%10==1 else -b[2]
        if b[0]==2521 and b[1]==k[3] and k[0]<=b[2]: s-=80
    return s
N=defaultdict(lambda:defaultdict(int));L=defaultdict(int);on=defaultdict(int)
for who,sk,to,vn,lv,st,c,n in O['H']:
    if who=='me' and to=='k3':
        if st=='land': N[sk][(vn,lv)]+=n
        elif st=='on': on[(sk,str(c),vn,lv)]+=n
for who,sk,to,vn,lv,c,st,was,n in O['L']:
    if who=='me' and to=='k3' and st=='land' and not was: L[(sk,c,vn,lv)]+=n
kinds=defaultdict(lambda:[0,0,0.]);bylv=defaultdict(lambda:[0,0,0.])
for sk in sorted(N,key=int):
    for b in BS.get(sk,[]):
        if b[0]!=2511 or b[4] or str(b[2]) not in C or C[str(b[2])][1]!=2: continue
        c=str(b[2]);T=defaultdict(lambda:[0,0,set()])
        for (vn,lv),n in N[sk].items():
            f=n-on[(sk,c,vn,lv)];g=L[(sk,c,vn,lv)]
            T[vn][0]+=g;T[vn][1]+=f;T[vn][2].add(lv)
            p=max(0,min(100,b[1]+resist(vn,c)))/100
            if p>0 and f>0:
                x=bylv[(lv-M.get(vn,0))//5*5,C[c][0]];x[0]+=g;x[1]+=f;x[2]+=p*f
        n=sum(t[1] for t in T.values())
        if n<60: continue
        print('%s card %s (l%d k%d) %d%% %d/%d :'%(sk,c,C[c][0],C[c][2],b[1],sum(t[0] for t in T.values()),n),' '.join('%s(%s%+d):%d/%d'%(vn,M.get(vn,'?'),resist(vn,c),t[0],t[1]) for vn,t in sorted(T.items(),key=lambda t:-t[1][1])[:14]))
print('\nplayer level - monster level, card level: got/hits expected')
print(' '.join('%s:%d/%d(%.0f)'%(k,*v) for k,v in sorted(bylv.items()) if v[1]>=40))
W=defaultdict(int)
for v,s,tr,to,land,lv,vn,n in O['IH']:
    if land: W[(v,s,tr)]+=n
print('\nworn items with any effect: item slot trigger hits');print(' '.join('%s/%d/%s:%d'%(*k,n) for k,n in sorted(W.items(),key=lambda x:-x[1])[:150] if n>=200))
