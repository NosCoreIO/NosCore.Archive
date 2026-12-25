from model import *
def spkey(r):
    m=[x for x in worn(r['eq']) if x[0] in(0,5,12)]
    return (r['cl'],r['mo'],r['up'],r['fa'][0],' '.join('%d.%d.%d.%d'%x for x in m),r['sc'][2],r['sc'][3],r['sl'][:0])
def fits(X):
    g=collections.defaultdict(list)
    for q in X:
        r=q['r']
        if not q['crit'] and r['mo'] and q['rate'] and q['el_on'] and not q['unk'] and q['res']<90: g[spkey(r)].append(q)
    F={}
    for k,L in g.items():
        if len(L)<20: continue
        n=len(L); L=L[::max(1,len(L)//200)]; best=(-1,0)
        for s in range(0,601,2):
            c=0
            for q in L:
                x=s+q['r']['fa'][1]-q['rate']; c+=(q['lo']+x*q['sl_lo'])*.985-3<=q['r']['d']<=(q['hi']+x*q['sl_hi'])*1.015+3
            best=max(best,(c,-s))
        F[k]=(-best[1],best[0]/len(L),n)
    return F
ok=lambda q:q['lo']*.985-3<=q['r']['d']<=q['hi']*1.015+3
def line(n,L):
    rt=sorted(q['r']['d']/((q['lo']+q['hi'])/2) for q in L); z=len(rt)
    print(f"{str(n):62.62} n={z:6} in={sum(map(ok,L))/z:.2f} {rt[z//10]:.2f} {rt[z//2]:.2f} {rt[z*9//10]:.2f}")
def by(t,f,L,mn=25,mx=40):
    print('##',t); g=collections.defaultdict(list)
    for q in L:
        x=f(q)
        for y in (x if isinstance(x,list) else [x]): g[y].append(q)
    for k,v in sorted(g.items(),key=lambda x:-len(x[1]))[:mx]:
        if len(v)>=mn: line(k,v)
def load_(p):
    R,E=rd(p); X=[]
    for r in R:
        if r['k']!='M' or r['d']<=0 or r['hm'] not in(0,5,3,6): continue
        try: q=predict(r,E)
        except Exception as e: continue
        if q: q['r']=r; X.append(q)
    F=fits(X)
    for q in X:
        f=F.get(spkey(q['r'])); q['fit']=f
        if f and q['rate']:
            x=f[0]+q['r']['fa'][1]-q['rate']; q['lo']+=x*q['sl_lo']; q['hi']+=x*q['sl_hi']; q['rate']+=x; q['slk']=True
    X=[q for q in X if q['lo']>5]
    # how well each outfit fits as a whole
    g=collections.defaultdict(list)
    for q in X: g[(spkey(q['r']),q['k'],q['sec'])].append(q)
    for L in g.values():
        s=sum(map(ok,L))/len(L)
        for q in L: q['gs']=s; q['gn']=len(L)
    return R,E,X,F,g
cards=lambda s:[p.split(':')[0] for p in s.split('|') if p]
if __name__=='__main__':
    R,E,X,F,g=load_(sys.argv[1])
    line('all',X)
    by('class morph crit unknownweapon unknownSP element',lambda q:(q['r']['cl'],q['r']['mo'],q['crit'],q['unk'],not q['slk'],q['el_on']),X,60,50)
    print('## outfits: spfit share n'); 
    for k,v in sorted(F.items(),key=lambda x:-x[1][2])[:45]: print(k[:7],v[0],round(v[1],2),v[2])
    print('## untransformed or no element, best and worst outfits')
    for k,L in sorted(((k,L) for k,L in g.items() if not k[0][1] and len(L)>40),key=lambda x:-len(x[1]))[:30]: line((k[0][0],k[0][3:7],k[1:]),L)
    G=[q for q in X if not q['unk'] and (q['slk'] or not q['el_on']) and q['gn']>=20 and q['gs']>=.4]
    line('GOOD',G); N=[q for q in G if not q['crit']]
    by('lead',lambda q:(q['lead'],q['crit']),G,25,40)
    by('own el, mon el, res',lambda q:(q['fe'],q['m']['el'],q['res']//20*20) if q['el_on'] else 'none',N)
    by('kind sec near crit',lambda q:(q['k'],q['sec'],q['near'],q['crit']),G)
    by('level diff',lambda q:q['L']//10*10,N)
    by('monster race',lambda q:(q['m']['race'],q['m']['rt']),N)
    by('skill',lambda q:(q['r']['cl'],q['r']['mo'],q['r']['sk'],q['k'],q['sec']),N,25,70)
    by('own card',lambda q:cards(q['r']['b']) or ['-'],N,25,60)
    by('target card',lambda q:cards(q['r']['mb']) or ['-'],N,25,60)
    by('worn item bonus types',lambda q:sorted({'%d/%d'%(e[0],e[1]) for e in q['ef'] if e[4][0]=='i'}) or ['-'],N,25,60)
