# frz.py hits3.jsonl.gz : on which part of a blow the "damage taken" card of the target acts (135 magic +20 %, 59 all +15 %)
from like import *
def card(r): return {c.split(':')[0] for c in r['mb'].split('|') if c}
def main():
    R,E=rd(sys.argv[1]); FX=fixed(R); R=[r for r in R if r['k']=='M' and r['d']>0 and r['hm'] in(0,5,3,6) and r['v'] not in FX and r.get('an') not in {x for _,x in combo_rows(r['sk'])}]
    by_=collections.defaultdict(list)
    for r in R: by_[spkey(r)].append(r)
    for cid,X in(('135',20),('59',15)):
        VS=[(),('attack',X),('physical',X),('final',X),('final',X/2),('final',X*1.5)]; T=collections.defaultdict(lambda:[0,0,0.])
        for key,L in by_.items():
            W=[r for r in L if cid in card(r)]
            if not W: continue
            N=[r for r in L if cid not in card(r) and not card(r)&{'59','135'}]
            def out(r,V,wet=0):
                m=MON.get(r['v'])
                if not m: return None
                w=m['w']; m['w']=w-wet
                try: return outcomes(r,E,V)
                except Exception: return None
                finally: m['w']=w
            B=[(r,o) for r in N if (o:=out(r,()))]; s=0; Q=[(r,o) for r,o in B if o[1]]
            if key[1]:
                if len(Q)<15 and any((out(r,()) or(0,0))[1] for r in W): continue
                if Q:
                    t=Q[::max(1,len(Q)//150)]; f=lambda s:sum(ll(o[0],r['d'],s) for r,o in t); s=max(range(0,260,4),key=f); s=max(range(s-3,s+4),key=f)
            def ok_(r,o): 
                x=s if o[1] else 0; return any((a+x*ea)*.99-2<=r['d']<=max(5,z+x*ez)*1.01+2 for _,a,z,ea,ez in o[0])
            g0=sum(ok_(r,o) for r,o in B)/len(B) if B else 0
            if B and len(B)>=15 and g0<.6: continue
            for r in W:
                c='crit' if r['hm'] in(3,6) else 'normal'; k=('melee','ranged','magic')[kind(skill(r['sk']),r['cl'])[0]]
                for wet in((0,5) if cid=='135' else (0,)):
                    for V in VS:
                        o=out(r,V,wet)
                        if not o: continue
                        t=T[k,r['cl'],r['mo'],c,'element' if o[1] else 'plain',V,wet]; t[0]+=1; t[1]+=ok_(r,o); t[2]+=ll(o[0],r['d'],s if o[1] else 0)
        print('##### target card',cid)
        for g in sorted({k[:5] for k in T}):
            q=sorted(((v[2],k[5:],v) for k,v in T.items() if k[:5]==g),reverse=True)
            print(g,q[0][2][0],'; '.join('%s w%d fit %d%% %.0f'%(' '.join(map(str,k[0])) or 'nothing',k[1],100*v[1]/v[0],l) for l,k,v in q[:9]))
if __name__=='__main__': main()
