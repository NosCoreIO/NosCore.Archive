# How much more the combo steps of a basic attack do: per skill and animation, the likeliest percentage on each place of the formula.
from like import *
import like
def scan(a):
    path,places=a; R,E=rd(path); FX=fixed(R); g=collections.defaultdict(list)
    for r in R:
        if r['k']!='M' or r['v'] in FX or r['d']<=0 or r['hm'] not in(0,5) or r.get('an') is None: continue
        g[spkey(r)].append(r)
    return R,E,g
def main(p):
    R,E,g=scan((p,0)); H=collections.defaultdict(list)
    for k,L in g.items():
        O=[(r,)+o for r in L for o in [safe(r,E,())] if o and max(x[2] for x in o[0])>5]
        ref=[x for x in O if not combo_rows(x[0]['sk'])] or [x for x in O if x[0]['an'] not in {a for _,a in combo_rows(x[0]['sk'])}]
        T=[x for x in ref if x[2]]; s=0
        if k[1] and T:
            t=T[::max(1,len(T)//150)]; f=lambda s:sum(ll(o,r['d'],s) for r,o,_ in t); s=max(range(0,260,4),key=f); s=max(range(s-3,s+4),key=f)
        elif k[1]: continue
        rr=[ins(r,o,s if u else 0) for r,o,u in ref]
        if len(rr)<15 or sum(rr)/len(rr)<.6: continue
        for r,o,u in O:
            if combo_rows(r['sk']): H[r['cl'],r['mo'],r['sk'],r['an']].append((r,s if u else 0))
    for k,L in sorted(H.items()):
        if len(L)<12: continue
        L=L[::max(1,len(L)//400)]; out=[]
        for place in('attack','physical','final'):
            best=max(((sum(ll(outcomes(r,E,(place,m))[0],r['d'],s) for r,s in L),m) for m in range(-10,61,1)))
            out.append('%s +%d%% (%.0f)'%(place,best[1],best[0]))
        print(k,combo_rows(k[2]),'n',len(L),' | '.join(out))
def safe(r,E,V):
    try: return outcomes(r,E,V)
    except Exception: return None
def ins(r,o,s): return any((a+s*ea)*.99-2<=r['d']<=max(5,z+s*ez)*1.01+2 for _,a,z,ea,ez in o)
if __name__=='__main__': main(sys.argv[1])
