#!/usr/bin/env python3
"""When a card's periodic HP lines land. Numbers only. usage: phase.py <game.json> <folder>..."""
import sys,os,json
from collections import Counter,defaultdict
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from num import LINE,I
import hashlib
G=json.load(open(sys.argv[1])) if __name__=='__main__' or len(sys.argv)>1 else {}
BC={int(k):[b for b in v if b[4]>0 and (b[0],b[1]) in((22,11),(22,12),(23,31),(23,32),(37,11),(37,12))] for k,v in G['BC'].items()}
BC={k:v for k,v in BC.items() if len(v)==1}
def work(fn):
    R=Counter();run={};me=None;mhp=0;lt=None;day=0;lastp=None;reg=None;lsu=-9;lrc=-9;hp=0;vals=[]
    for l in open(fn,encoding='latin1'):
        m=LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5
        t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
        if lt is not None and lt-t>43200: day+=86400
        lt=t;t+=day
        if g[b+4] in('Client','S'): continue
        f=g[10].split(' ');h=f[0]
        def close(k,full,c):
            s,e,lv,p,L=run.pop((k,c));T=BC[c][0][4];w='me' if k==me else 'm'
            D=round(e-s)
            if full or t>=e-.3:
                R[('n',w,T,D,len(L),)]+=1
                if L: R[('first',w,T,D,int(L[0]*2)/2)]+=1;R[('toend',w,T,D,int((D-L[-1])*2)/2)]+=1
                for x,y in zip(L,L[1:]): R[('gap',w,T,round(y-x,1))]+=1
            else: R[('cut',w,T,D)]+=1
        try:
            if h=='c_info': me=('1',f[6])
            elif h=='at': 
                me=('1',f[1]);run={k:v for k,v in run.items() if k[0]==me};reg=lastp=None
            elif h=='stat':
                a=int(f[1]);mhp=int(f[2])
                if a>hp and hp and t-lsu>.3 and t-lrc>.3:
                    if lastp and t-lastp<30: R[('regen-pulse mod2',round((t-lastp)%2,1))]+=1
                    if reg and t-reg<30: R[('regen-regen mod2',round((t-reg)%2,1))]+=1
                    reg=t
                hp=a
            elif h=='su': 
                if ('1',f[4])==me or ('1',f[2])==me: lsu=t
                if f[11]=='0':
                    for x in [x for x in run if x[0]==(f[3],f[4])]: run.pop(x)
            elif h in('die','out'):
                for x in [x for x in run if x[0]==(f[1],f[2])]: run.pop(x)
            elif h=='bf':
                k=(f[1],f[2]);q=f[3].split('.');c=int(q[1]);d=int(q[2])
                if c not in BC: continue
                if (k,c) in run: close(k,d==0 and t>=run[(k,c)][1]-.3,c)
                if d>0 and (k==me or k[0]=='3'):
                    b=BC[c][0];lv=int(f[4]);p=b[2]
                    if b[5]: p=max(1,lv//max(1,p)) if b[6] else p*max(1,lv)
                    if b[0]==37: p=mhp*p//100 if k==me else -99
                    run[(k,c)]=[t,t+d/10,lv,p,[]]
            elif h in('rc','dm'):
                k=(f[1],f[2]);a=int(f[3])
                if k==me: lrc=t
                for (k2,c),z in list(run.items()):
                    if k2!=k or t>z[1]+.5: continue
                    others=[y[3] for (k3,c3),y in run.items() if k3==k and c3!=c and t<=y[1]+.5]
                    if abs(a-z[3])<=1 or any(abs(a-z[3]-o)<=1 for o in others):
                        if z[4] and t-z[0]-z[4][-1]<.5: continue
                        z[4].append(t-z[0])
                        if k==me:
                            if lastp and .5<t-lastp<30: R[('pulse-pulse mod2',round((t-lastp)%2,1))]+=1
                            lastp=t
            for (k,c),z in list(run.items()):
                if t>z[1]+1: close(k,True,c)
        except(ValueError,IndexError): continue
    return R
if __name__=='__main__':
    u=[];seen=set()
    for p in sys.argv[2:]:
        for d,_,fs in os.walk(p):
            for x in fs:
                if x.lower().endswith(('.txt','.log')):
                    fn=os.path.join(d,x)
                    with open(fn,'rb') as z: q=z.read(60000)
                    h=hashlib.md5(q).hexdigest()
                    if len(q)>3000 and h not in seen: seen.add(h);u.append(fn)
    u.sort(key=os.path.getsize,reverse=True);R=Counter()
    with Pool(10) as pool:
        for r in pool.imap_unordered(work,u,1): R.update(r)
    T=defaultdict(dict)
    for k,n in R.items(): T[k[:-1]][k[-1]]=n
    for k,v in sorted(T.items(),key=str):
        if sum(v.values())>=4: print(*k,'|',' '.join('%s:%d'%(a,b) for a,b in sorted(v.items())))
