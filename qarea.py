"""usage: qarea.py <num outdir> <game.json>"""
import json,sys
from collections import defaultdict,Counter
d,G=sys.argv[1],json.load(open(sys.argv[2]))
S,M=[{int(k):v for k,v in G[x].items()} for x in('S','M')]
def within(a,b,r): return a<=r and b<=r and a+b<=2*((2*r+1)//3)+1
IN=defaultdict(lambda:[0,0]);V=defaultdict(lambda:[0,0]);OUT=defaultdict(Counter);TOT=defaultdict(Counter)
for l in open(d+'/area.tsv'):
    sk,an,vn,a,b,hit,n=[int(x) if x.lstrip('-').isdigit() else x for x in l.split()]
    s=S.get(sk)
    if not s or s[3]==0 or s[4] or an!=('target' if s[0]==0 else 'caster'): continue
    sz=M.get(vn,[0])[0]
    if within(a,b,max(0,s[3]+sz-1)):
        x=IN[(sk,vn)];x[1-hit]+=n;V[vn][1-hit]+=n
    if sz==0:
        TOT[sk][a]+=n
        if hit: OUT[sk][a]+=n
good={v for v,(h,m) in V.items() if h>=20 and h/(h+m)>=.5}
print('kinds struck in over half of the cases:',len(good),'of',len(V))
R=defaultdict(lambda:[0,0,0,0]);W=defaultdict(Counter)
for (sk,vn),(h,m) in IN.items():
    x=R[sk]
    if vn in good: x[0]+=h;x[1]+=m
    else: x[2]+=h;x[3]+=m;W[sk][vn]+=m
print('skill ttype hit range area class cast | good kinds hit miss | other kinds hit miss | most missed kinds')
for k,x in sorted(R.items(),key=lambda z:z[1][0]/max(1,sum(z[1][:2]))):
    if sum(x[:2])>=25 and x[0]/sum(x[:2])<.75: print(k,*S[k][:4],*S[k][6:],'|',*x,'|',W[k].most_common(3))
print('missed kinds overall:',[(v,h,m) for v,(h,m) in sorted(V.items(),key=lambda z:-z[1][1])[:40]])
print('\nreach: skill area class | distance:hit/all for small monsters')
for k,c in sorted(OUT.items()):
    n=sum(c.values());far=sum(v for a,v in c.items() if a>S[k][3])
    if n>=30 and far/n>.05: print(k,S[k][0],S[k][3],S[k][6],'|',' '.join('%d:%d/%d'%(a,c[a],TOT[k][a]) for a in range(0,13)))
