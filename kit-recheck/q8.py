#!/usr/bin/env python3
"""What fills the Act 6.1 camp gauges and what opens with a camp, numbers only. usage: q8.py out.txt folder..."""
import sys,os,hashlib,re
from collections import Counter,defaultdict
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ctx import parse
IDS={'2198','2220','2238','2239','2240','2241','2246'}
num=lambda x:x if re.fullmatch(r'-?\d{1,5}',x) else '#'
def hms(t): t=int(t)%86400; return '%02d:%02d:%02d'%(t//3600,t//60%60,t%60)
ACT=lambda m:m.isdigit() and (227<int(m)<241 or 2599<int(m)<2610)
def work(fn):
    mob={};mp='?';me=None;a=None;K=[];R=[];L=[];stay=Counter();got=Counter();last=0;act=None;ev=-99;won=None
    for l in open(fn,encoding='latin1'):
        r=parse(l)
        if not r or r[1]: continue
        t,c,p=r;f=p.split(' ');h=f[0]
        try:
            if h=='c_info': me=f[6]
            elif h=='c_map': mob={}
            elif h=='at':
                stay[mp]+=max(0,min(600,t-last));last=t;mp=f[2]
                if ACT(mp): L.append((t,'enter %s, gauges %s'%(mp,a)))
            elif h=='in' and f[1]=='3': mob[f[3]]=f[2]
            elif h=='su' and len(f)>12 and f[3]=='3' and f[11]=='0' and ACT(mp): K.append((t,mp,mob.get(f[4],'?'),'own' if f[2]==me else 'other'))
            elif h=='act6' and len(f)>9:
                got['act6 '+mp]+=1
                n=(f[3],f[4],f[7],f[8])
                if a and n!=a:
                    for w,i in(('first',0),('second',2)):
                        if n[i]!=a[i]: R.append((t,mp,w,int(n[i])-int(a[i])))
                    if (n[1],n[3])!=(a[1],a[3]): L.append((t,'camps %s -> %s on %s'%(a,n,mp)));ev=t
                a=n
            elif h=='msgi' and len(f)>2 and f[2] in IDS: got[f[2]+' '+mp]+=1
            elif h=='gp' and ACT(mp) and (f[4] not in('-1','0','1','2') or t-ev<6): L.append((t,'gp '+' '.join(num(x) for x in f[1:])+' on '+mp))
            elif t-ev<4 and ACT(mp) and h not in('mv','su','ct','st','cond','stat','in','out','bf','bf_e','eff','die','sr','drop','get','lev','say','sayi','spk','rest','dir','pst','ncif','cancel','act6','guri','c_mode','eq','pairy','sayt','sayitemt','bsinfo','msgi'):
                L.append((t,'   with it: '+h+' '+' '.join(num(x) for x in f[1:9])))
        except (IndexError,ValueError): pass
    return K,R,L,got
if __name__=='__main__':
    fs=[os.path.join(d,x) for p in sys.argv[2:] for d,_,n in os.walk(p) for x in n if x.lower().endswith(('.txt','.log'))]
    best={}
    for x in sorted(fs):
        k=hashlib.md5(open(x,'rb').read(60000)).hexdigest()
        if k not in best or os.path.getsize(x)>os.path.getsize(best[k]): best[k]=x
    F=sorted(best.values(),key=os.path.getmtime)
    G=Counter();T=defaultdict(Counter);steps=defaultdict(Counter);Z=[]
    with Pool(7) as p:
        for i,(K,R,L,got) in enumerate(p.imap(work,F)):
            G.update(got)
            for t,m,w,d in R: steps[w][d]+=1
            if not R: 
                if L: Z.append((i,L))
                continue
            t0,t1=min(x[0] for x in R),max(x[0] for x in R)
            for t,m,v,who in K:
                if not t0<=t<=t1: continue
                near={w for tt,_,w,_ in R if -0.2<=tt-t<=0.6}; before={w for tt,_,w,_ in R if 1.2<=t-tt<=2.0}
                c=T[(m,v,who)];c['kills']+=1
                for w in near: c['rise of '+w]+=1
                for w in before: c['rise of %s 1-2 s earlier (chance)'%w]+=1
            Z.append((i,L))
    with open(sys.argv[1],'w') as o:
        o.write('## maps each line reached\n')
        for k,n in sorted(G.items()): o.write('%s: %d\n'%(k,n))
        o.write('## step sizes\n')
        for w,c in steps.items(): o.write(w+' '+' '.join('%+d:%d'%x for x in sorted(c.items()))+'\n')
        o.write('## kills in view (map, monster, whose) and how often a gauge rose with one\n')
        for k,c in sorted(T.items(),key=lambda x:-x[1]['kills']): o.write(' '.join(k)+': '+', '.join('%s %d'%x for x in c.items())+'\n')
        o.write('## portals, arrivals and what came with a camp opening or closing\n')
        for i,L in Z:
            o.write('# recording %d\n'%i)
            for t,x in L: o.write(hms(t)+' '+x+'\n')
