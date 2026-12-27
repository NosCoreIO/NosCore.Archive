#!/usr/bin/env python3
"""Tattoos cast by anyone: is the caster transformed, and which card follows on the caster.
Read-only. Prints numbers only: no names, no player ids. usage: tat2.py <folder>..."""
import sys,os,re,json
from collections import Counter
from multiprocessing import Pool
PACK=re.compile(r'(?:^|[\s"\]])((?:su|c_mode|in|bf|c_map|guri|eff|pairy|at) .+)$')
TAT={671,*range(686,717),755}
def lines(fn):
    for l in open(fn,encoding='latin1'):
        l=l.rstrip('\r\n ')
        if fn.lower().endswith('.jsonl'):
            try: o=json.loads(l)
            except ValueError: continue
            for v in (o.values() if isinstance(o,dict) else []):
                if isinstance(v,str) and ' ' in v: yield v
        elif ' su ' in l or '\tsu ' in l or 'c_mode 1 ' in l or 'in 1 ' in l or 'bf ' in l or 'c_map' in l:
            m=PACK.search(l)
            if m: yield m[1]
def work(fn):
    look={};cast=Counter();card=Counter();morphs=Counter();last={};n=0;hits=Counter()
    try:
        for p in lines(fn):
            f=p.split(' ');h=f[0]
            try:
                if h=='c_map': look={};last={}
                elif h=='c_mode' and f[1]=='1': look[f[2]]=int(f[3])
                elif h=='in' and f[1]=='1' and len(f)>23 and f[23].lstrip('-').isdigit(): look[f[4]]=int(f[23])
                elif h=='su' and f[1]=='1' and f[5].isdigit() and int(f[5]) in TAT:
                    n+=1;m=look.get(f[2]);k='unknown' if m is None else 'plain' if m==0 else 'transformed' if m<200 else 'other look'
                    cast[(k,'on self' if f[3]=='1' and f[4]==f[2] else 'on other')]+=1
                    if m: morphs[m]+=1
                    last[f[2]]=(n,int(f[5]))
                elif h=='bf' and f[1]=='1' and f[2] in last:
                    c=f[3].split('.');card[(last[f[2]][1],c[1])]+=1
            except (ValueError,IndexError): continue
    except OSError: return None
    return cast,card,morphs,n
if __name__=='__main__':
    fs=[os.path.join(d,n) for a in sys.argv[1:] for d,_,ns in os.walk(a) for n in ns if n.lower().endswith(('.txt','.log','.jsonl'))]
    T=[Counter() for _ in range(3)];t=0
    with Pool(max(1,(os.cpu_count() or 2)//2)) as P:
        for r in P.imap_unordered(work,fs):
            if not r: continue
            t+=r[3]
            for a,b in zip(T,r): a.update(b)
    print('files',len(fs),'tattoo casts',t)
    print('look of the caster',sorted(T[0].items(),key=str))
    print('looks',T[2].most_common(40))
    print('cards on the caster after its cast',[x for x in T[1].most_common(400) if 1500<=int(x[0][1] or 0)<=1829][:60])
