# mag.py cmp2.csv : which part of a monster's blow the 20 % less damage of card 510 takes off. The mana shield's 30 % is known.
import sys,io,contextlib,itertools,math,random
sys.argv=['fit2.py',sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()): exec(open('fit2.py').read())
SH={'510':.7,'156':.8,'1448':.8}
ids=lambda x:{b.split(':')[0] for b in x['buffs'].split('|')}
P=[x for x in C if x['kind']=='P' and not x['mbuffs'] and x['mode'] in('0','5','3','6') ]
K15=set(open('cards15.txt').read().split())
P=[x for x in P if not (ids(x)&K15)-set(SH) and len(ids(x)&set(SH))<2]
FL=sorted({x['file'] for x in P if ids(x)&set(SH)})
has=lambda x:next(iter(ids(x)&set(SH)),'')
def parts(x):
    cr=x['mode'] in('3','6'); _,_,o,f=rng(x); k=1+i(x['critr'])/100 if cr else 1
    lead=i(x['up'])-i(x['dup']); D=i(x['def'])*(1+ub(-lead) if lead<0 else 1); g=i(x['lvl'])-i(x['tlevel']); A=[(i(x[m])+g)*(1+ub(lead)) for m in('min','max')]
    return [(p,p*(k-1),e,f,a,D) for (p,e),a in zip(o,A)]
def fit(T,g,t=.01):
    n=0; ll=0
    for x in T:
        a,b=[g(*z) for z in parts(x)]; a=a*(1-t)-1; b=max(5,b)*(1+t)+1; ok=a<=i(x['damage'])<=b; n+=ok; ll+=math.log(.03/max(50,2*i(x['damage']))+(.97/(b-a) if ok else 0))
    return round(100*n/len(T)),round(ll,1)
for f in FL:
    for cr in(False,True):
        T=[x for x in P if (f is None or x['file']==f) and (x['mode'] in('3','6'))==cr and max(q[0]+q[2] for q in parts(x))>40]
        for h in('','510','156','1448'):
            S=[x for x in T if has(x)==h]
            if len(S)<12: continue
            z=[parts(x)[1] for x in S]; tot=sum(sum(q[:4]) for q in z)
            print('\n## file',f or 'both','crit' if cr else 'normal','card '+h if h else 'without',len(S),'share of the blow: physical %.2f critical %.2f element %.2f flat %.2f'%tuple(sum(q[j] for q in z)/tot for j in range(4)),'monster levels',sorted({i(x['lvl']) for x in S})[:12])
            m=SH.get(h,1); R=[]
            for al in(1,1.02,1.04,1.06,1.08,1.1):
                if not h: R.append((fit(S,lambda p,c,e,q,A,D:al*(p+c+e+q)),al,'nothing')); R.append((fit(S,lambda p,c,e,q,A,D:al*(p+c)+e+q),al,'only physical raised')); R.append((fit(S,lambda p,c,e,q,A,D:p+c+al*e+q),al,'only element raised')); continue
                for s in itertools.product((1,.8),repeat=4): R.append((fit(S,lambda p,c,e,q,A,D:m*al*(p*s[0]+c*s[1]+e*s[2]+q*s[3])),al,'less of: '+'+'.join(n for n,v in zip(('physical','critical','element','flat'),s) if v<1)))
                R.append((fit(S,lambda p,c,e,q,A,D:m*al*(max(0,A*.8-D)*(1+c/max(p,1e-9))+e+q)),al,'less of the attack before defence'))
            for r in sorted(R,key=lambda r:-r[0][1])[:9]: print('  fit %d%% loglik %.1f'%r[0],'x%.2f'%r[1],r[2])
            print('  at x1.00:',*['%s %d%% %.1f;'%(r[2],*r[0]) for r in R if r[1]==1])
print('\n## the other cards of type 15 in the recordings')
K=K15
import collections
g=collections.defaultdict(list)
for x in C:
    if x['kind'] in 'PM' and not x['mbuffs']:
        for b in x['buffs'].split('|'):
            if b.split(':')[0] in K: g[x['kind'],b.split(':')[0]].append(x)
for k,T in sorted(g.items(),key=lambda z:-len(z[1])):
    T=[x for x in T if x['mode'] in('0','5') and max(q[0]+q[2] for q in parts(x))>40]
    if len(T)>=8: print(k,len(T),sorted(((fit(T,lambda p,c,e,q,A,D:v/100*(p+c+e+q)),v/100) for v in range(30,180,5)),key=lambda r:-r[0][1])[:4])
