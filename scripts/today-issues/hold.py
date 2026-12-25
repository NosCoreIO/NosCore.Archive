# hold.py cmp2.csv <captures dir> : what card 510 does to a blow, on the character and on HP and MP. Aggregates only.
import sys,csv,collections,os,re
sys.argv=[sys.argv[0]]+sys.argv[1:]
import io,contextlib
A=sys.argv[:]; sys.argv=['fit2.py',A[1]]
with contextlib.redirect_stdout(io.StringIO()): exec(open('fit2.py').read())
P=[x for x in C if x['kind']=='P' and not x['mbuffs'] and x['mode'] in('0','5','3','6')]
has=lambda x:'510:' in x['buffs']
fl={x['file'] for x in P if has(x)}&{x['file'] for x in P if not has(x)}
def best(T,cr):
    T=[x for x in T if (x['mode'] in('3','6'))==cr and rng(x,crit=cr)[1]-rng(x,crit=cr)[3]>40]
    if len(T)<15: return
    def F(g):
        c=0
        for x in T:
            _,_,o,f0=rng(x,crit=cr); a,b=[g(p,e,f0,x) for p,e in o]; c+=a*.99-1<=i(x['damage'])<=max(5,b)*1.01+1
        return round(100*c/len(T))
    w=lambda f:lambda p,e,q,x:(p+e+q)*f
    t=sorted(((F(w(f/100)),f/100) for f in range(40,111,2)),reverse=True)[:4]
    s=['n',len(T),'whole hit best',*t]
    if cr:
        for f in(.7,.8): s+=['base-only %.1f=%d'%(f,F(lambda p,e,q,x:p+e+q-(1-f)*(p/(1+i(x['critr'])/100)+e+q))),'whole %.1f=%d'%(f,F(w(f)))]
    return ' '.join(map(str,s))
print('files with and without',len(fl))
for f in sorted(fl):
    for h in(True,False):
        T=[x for x in P if x['file']==f and has(x)==h]; print('file',f,'card' if h else 'without',best(T,False),'| crit',best(T,True))
print('all: with',best([x for x in P if has(x)],False)); print('crit with',best([x for x in P if has(x)],True))
for h in (True,False):
    g=collections.Counter()
    for x in P:
        if x['file'] in fl and has(x)==h:
            for b in x['buffs'].split('|'): g[b.split(':')[0]]+=1
    print('cards borne','with' if h else 'without',g.most_common(15))
# HP and MP around one blow
import multiprocessing as mp
from ext import lines
def w(p):
    me=None; card=False; last=None; hits=[]; cast=False; out=[]
    for l in lines(p):
        t=l.strip().split(' '); h=t[0]
        try:
            if h=='c_info':
                k=next((k for k in range(5,len(t)-9) if t[k].isdigit() and len(t[k])>=4),None); me=t[k] if k else me
            elif h=='bf' and t[1]=='1' and t[2]==me and t[3].split('.')[1]=='510': card=t[3].split('.')[2]!='0'
            elif h=='su' and me:
                if t[1]=='1' and t[2]==me: cast=True
                if t[3]=='1' and t[4]==me and t[1]=='3': hits.append(int(t[13]))
            elif h=='stat':
                now=(int(t[1]),int(t[3]))
                if last and len(hits)==1 and hits[0]>30 and not cast: out.append((card,hits[0],last[0]-now[0],last[1]-now[1]))
                last=now; hits=[]; cast=False
        except (IndexError,ValueError): pass
    return out
if __name__=='__main__':
    import ext; ext.KEEP=re.compile(rb'(?:^|[\s"\]])(?:c_info|bf|su|stat) ')
    files=[os.path.join(r,f) for r,_,fs in os.walk(A[2]) for f in fs if f.lower().endswith(('.txt','.log','.jsonl'))]
    with mp.get_context('fork').Pool() if hasattr(os,'fork') else contextlib.nullcontext() as p:
        R=[x for f in files for x in w(f)] if p is None else [x for r in p.map(w,files) for x in r]
    for c in(True,False):
        g=collections.Counter((round(h/d,2),round(m/d,2)) for k,d,h,m in R if k==c); print('one blow between two bars, card',c,sum(g.values()),'(HP lost / shown, MP lost / shown):',g.most_common(14))
