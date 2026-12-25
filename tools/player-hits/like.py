# Which reading of the formula makes the recorded hits likeliest. like.py hits.jsonl.gz
from job import *
import math,itertools,multiprocessing as mp
def chances(L,r,m,el):
    a,d=[],[]
    for t,s,f,x,src in L:
        if x==0 or f==0: continue
        c=(abs(f)/100,abs(x) if f>0 else -abs(x),src)
        if t==8 and s==0: a.append(c)
        elif t==5 and s==2: d.append(c)
        elif t==86 and s==2 and m['lv']>=r['lv']: d.append(c)
        elif t==90 and s==0 and el==1: d.append(c)
    return a,d
def outcomes(r,E,V):
    sk=skill(r['sk']); m=MON.get(r['v'])
    if not sk or not m: return None
    cl=r['cl']; k,sec=kind(sk,cl); sc=r['sc']; o=7 if sec else 0
    up,lo,hi=sc[o+1],sc[o+2],sc[o+3]; cr=sc[o+6]
    ef=effects(r); W={('i%d'%v):s for s,v,_,_ in worn(r['eq'])}
    off=lambda e:W.get(e[4])==(0 if sec else 5)
    if 'usedweapon' in V: ef=[e for e in ef if not off(e)]
    if 'usedweapon8' in V: ef=[e for e in ef if not(e[0]==8 and off(e))]
    if 'usedweapon7' in V: ef=[e for e in ef if not(e[0]==7 and off(e))]
    if 'usedweapon14' in V: ef=[e for e in ef if not(e[0]==14 and off(e))]
    se=[(t,s,bl(f,r['lv']),bl(x,r['lv']),'s') for t,s,f,x,_ in sk['bc']]; cards=[e for e in ef if e[4][0]=='c']
    S=lambda L,t,s:sum(e[2] for e in L if e[0]==t and e[1]==s)
    crit=r['hm'] in(3,6); up+=S(cards,3,4); w=weapon(E,r['eq'],sec)
    D,Da=[(m['c'],m['ac']),(m['d'],m['ad']),(m['g'],m['ag'])][k]
    D+=0
    lead=max(0,up)-m['up']; b=UB[min(13,abs(lead))]; wl=wh=0
    if lead<0: D+=int(Da*b)
    elif lead>0:
        if w[1] is None: return None
        wl,wh=w[1],w[2]
    flat=15+S(se,3,0)+S(se,3,k+1)+S(cards,3,0)+S(cards,3,k+1)
    c0=lo
    if crit: c0=lo+(wh-wl)//2 if wh else (lo+hi)//2
    Al=c0+flat+int((((wl+wh)//2) if crit else wl)*b if lead>0 else 0); Ah=hi+flat+int(wh*b if lead>0 else 0)
    mor=S(ef,18,0)
    L=r['lv']-(r['ml'][0] if r['ml'][0]>0 else m['lv'])+mor
    el=sk['t'][5]; fe,fr=r['fa']; on=(el==fe and fe) or (el==0 and r['mo']==0 and fe)
    res=[0,m['f'],m['w'],m['l'],m['k']][fe] if fe<5 else 0
    res+=S(ef,14,0)+S(ef,14,fe)+S(se,14,0)+S(se,14,fe)
    F=S(ef,7,4)+S(ef,7,fe-1)+S(se,7,4)+S(se,7,fe-1)
    P=100+S(ef,44,1)+S(ef,4,4)
    near=k==1 and 0<=r['ds']<=1 and not any(e[0]==16 and e[1]==2 for e in ef+se)
    cb=cr+S(cards,5,1)+S(se,5,1); ca,cd=chances(ef+se,r,m,fe if on else 0)
    if len(ca)+len(cd)>5: return None
    mu=(100-res)/100*B[fe][min(4,m['el'])] if on else 0
    out=[]; rt=fr if el else 0
    for roll in itertools.product((0,1),repeat=len(ca)+len(cd)):
        p=1; pa=pd=0
        for i,(x,c) in enumerate(zip(roll,ca+cd)):
            q=min(1,c[0]); p*=q if x else 1-q
            if x:
                if i<len(ca): pa+=c[1]
                else: pd+=c[1]
        if p<=0: continue
        def f(A):
            cp=V[1] if len(V)==2 else 0
            if cp and V[0]=='attack': A=A*(1+cp/100)
            if 'a8_total' in V: g8=pa; A8=A
            elif 'a8_phys' in V: g8=0; A8=A
            elif 'a8_noelem' in V: g8=0; A8=A*(1+pa/100)
            else: g8=0; A8=A=A*(1+pa/100)
            d=A8-D
            if near and 'nonear' not in V: d*=.7
            if 'a8_phys' in V: d*=1+pa/100
            if cp and V[0]=='physical': d*=1+cp/100
            if 'levelbefore' in V: d+=L
            if crit: d+=max(0,d)*cb/100
            if 'nolevel' not in V and 'levelbefore' not in V: d+=L
            eA=A
            if 'elemlevel' in V: eA=A+L
            e0=F*mu; e1=(eA+100)*mu/100
            if 'crit_elem' in V and crit: e0*=1+cb/100; e1*=1+cb/100
            d=max(0,d); q=1+pd/100
            if 'd5_phys' in V: d*=q; q=1
            g=(P+g8)/100*q*(1+cp/100 if cp and V[0]=='final' else 1)
            if 'd5_sum' in V: g=(P+g8+pd)/100
            pr=ld(m['lv']) if 'noprot' not in V else 0
            return (d+e0+e1*rt)*g-pr, e1*g
        a,ea=f(Al); z,ez=f(Ah); out.append((p,a,z,ea,ez))
    return out,bool(el and on and r['mo'])
def ll(O,d,s):
    x=0
    for p,a,z,ea,ez in O:
        a=max(1,a+s*ea); z=max(5,z+s*ez); a=a*.995-2; z=z*1.005+2
        if a<=d<=z: x+=p/(z-a)
    return math.log(.03/max(50,2*d)+.97*x)
def combo_rows(sk):
    c=SK[sk].get('FCOMBO') if sk in SK else None; return [] if not c else [(int(c[i]),int(c[i+1])) for i in(3,6,9) if int(c[i])]
def fixed(R):
    # monsters that take the same amount from every blow
    c=collections.Counter((r['v'],r['d']) for r in R if r['k']=='M' and r['d']>0); n=collections.Counter(r['v'] for r in R if r['k']=='M' and r['d']>0)
    return {v for (v,d),x in c.items() if x>10 and x>.15*n[v]}
def run(a):
    path,V=a; R,E=rd(path); g=collections.defaultdict(list); FX=fixed(R)
    R=[r for r in R if r['v'] not in FX and r.get('an') not in {x for _,x in combo_rows(r['sk'])}]
    for r in R:
        if r['k']!='M' or r['d']<=0 or r['hm'] not in(0,5,3,6): continue
        try: o=outcomes(r,E,V)
        except Exception: o=None
        if o and max(x[2] for x in o[0])>5: g[spkey(r)].append((r,)+o)
    res={}
    for k,L in g.items():
        T=[x for x in L if x[2]]; s=0
        if k[1] and T:
            if len(T)<15: continue
            t=T[::max(1,len(T)//120)]
            f=lambda s:sum(ll(o,r['d'],s) for r,o,_ in t)
            s=max(range(0,260,4),key=f); s=max(range(s-3,s+4),key=f)
        def hit(r,o,u):
            x=s if u else 0
            return any(a+x*ea>-9e9 and (a+x*ea)*.99-2<=r['d']<=max(5,z+x*ez)*1.01+2 for _,a,z,ea,ez in o)
        rows=[(r['sk'],r['hm'] in(3,6),r['f'],r['s'],ll(o,r['d'],s if u else 0),hit(r,o,u),r['v']) for r,o,u in L]
        res[k]=(s,rows)
    return V,res
if __name__=='__main__':
    VS=[(),('usedweapon8',),('usedweapon14',),('a8_total',),('a8_phys',),('a8_noelem',),('d5_phys',),('d5_sum',),('levelbefore',),('elemlevel',),('crit_elem',),('nonear',)]
    with mp.Pool(max(2,(os.cpu_count() or 4)-2)) as p: Q=dict(p.imap_unordered(run,[(sys.argv[1],v) for v in VS]))
    base=Q[()]; good=set()
    print('## outfits: n share fitted-sp-rate')
    for k,(s,rows) in sorted(base.items(),key=lambda x:-len(x[1][1])):
        sh=sum(x[5] for x in rows)/len(rows)
        if sh>=.5: good.add(k)
        if len(rows)>=60: print(k[:7],len(rows),round(sh,2),s)
    print('good outfits',len(good),'hits',sum(len(base[k][1]) for k in good))
    BA={k:{(x[2],x[3]):x for x in rows} for k,(s,rows) in base.items() if k in good}
    print('## variants: gain in log likelihood over ours (positive = better), by outfit class/morph, hits whose odds change')
    for V in VS[1:]:
        t=0; c=collections.Counter(); n=collections.Counter(); up=dn=0
        for k in BA:
            if k not in Q[V]: continue
            for x in Q[V][k][1]:
                y=BA[k].get((x[2],x[3]))
                if not y: continue
                d=x[4]-y[4]; t+=d; c[k[:2]]+=d
                if abs(d)>.3: n[k[:2]]+=1; up+=d>0; dn+=d<0
        print(V,round(t),'better',up,'worse',dn,{k:(round(v),n[k]) for k,v in c.most_common()})
    print('## share per skill in good outfits'); g=collections.defaultdict(list)
    for k in BA:
        for x in BA[k].values(): g[k[0],k[1],x[0],x[1]].append(x[5])
    for k,v in sorted(g.items(),key=lambda x:-len(x[1]))[:50]: print(k,len(v),round(sum(v)/len(v),2))
    # outfits that do not fit: per monster
    print('## not fitting: class morph monster lv(mon) n med ratio to the middle at the fitted rate')
    R,E=rd(sys.argv[1]); g=collections.defaultdict(list); FX=fixed(R); print('fixed',sorted(FX)); R=[r for r in R if r['v'] not in FX and r.get('an') not in {x for _,x in combo_rows(r['sk'])}]
    for r in R:
        if r['k']!='M' or r['d']<=0 or r['hm'] not in(0,5): continue
        k=spkey(r)
        if k in good: continue
        try: o=outcomes(r,E,())
        except Exception: o=None
        if o: s=base[k][0] if k in base and o[1] else 0; m=o[0][0]; g[r['cl'],r['mo'],r['v'],MON[r['v']]['lv'],MON[r['v']]['hp']].append((r['d'],r['d']/max(1,(m[1]+m[2])/2+s*(m[3]+m[4])/2)))
    for k,v in sorted(g.items(),key=lambda x:-len(x[1]))[:60]:
        d=sorted(x[0] for x in v); q=sorted(x[1] for x in v); n=len(v); print(k,n,'d',d[n//10],d[n//2],d[n*9//10],'x',*(round(q[i],2) for i in(n//10,n//2,n*9//10)))
