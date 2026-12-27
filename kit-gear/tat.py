#!/usr/bin/env python3
"""Tattoos in recordings: level against the card they cause, and whether they are listed and cast while transformed.
Read-only. Prints numbers only: no names, no player ids. usage: tat.py <folder>..."""
import sys,os,re
from collections import Counter
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(Client|Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t([RS])\s*\tW\s*\t)(.+)$')
TAT={671,*range(686,717),755}
def work(fn):
    ski=Counter();cards=Counter();casts=Counter();other=Counter();bars=Counter();rows=0;stat=Counter()
    me=None;lev={};sp=False;last=None;ask=None
    try: fh=open(fn,encoding='latin1')
    except OSError: return None
    for l in fh:
        m=LINE.match(l.rstrip('\r\n '))
        if not m: continue
        rows+=1
        g=m.groups();b=0 if g[4] else 5;t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
        c=g[b+4] in('Client','S');p=g[10];f=p.split(' ')
        try:
            if c:
                if f[0].isdigit() and len(f)>1: f=f[1:]
                if f[0]=='u_s' and f[1].isdigit() and 40<=int(f[1])<=44: ask=(t,int(f[1]))
                continue
            h=f[0]
            if h=='c_info' and len(f)>6: me=f[6]
            elif h=='c_mode' and f[1]=='1' and f[2]==me: sp=f[3] not in('0',) and int(f[3])<200
            elif h=='sp': pass
            elif h=='ski':
                k=[x for x in f[1:] if x.split('|')[0].isdigit() and int(x.split('|')[0]) in TAT]
                lev.update({int(x.split('|')[0]):x.split('|')[1] if '|' in x else '-' for x in k})
                first=f[3] if len(f)>3 else '0'
                ski[('morph' if sp else 'plain','tattoos' if k else 'none')]+=1
                for x in k: bars[(x,'morph' if sp else 'plain')]+=1
            elif h=='cancel' and ask and t-ask[0]<2: casts[('refused','morph' if sp else 'plain')]+=1;ask=None
            elif h=='su' and len(f)>5 and f[5].isdigit() and int(f[5]) in TAT:
                last=(t,f[1],f[2],int(f[5]))
                if f[2]==me: casts[('cast','morph' if sp else 'plain')]+=1;ask=None
            elif h=='bf':
                k=f[3].split('.')
                if len(k)>1 and 1500<=int(k[1])<=1829:
                    n=int(k[1]);own=f[1]=='1' and f[2]==me
                    if last and t-last[0]<1: cards[(last[3],lev.get(last[3]) if own and last[2]==me else '?',n%10,n//10*10,k[2],f[1])]+=1
                    else: other[(n,k[2],own)]+=1
        except (ValueError,IndexError): continue
    return ski,cards,casts,other,bars,rows
if __name__=='__main__':
    fs=[os.path.join(d,n) for a in sys.argv[1:] for d,_,ns in os.walk(a) for n in ns if n.lower().endswith(('.txt','.log'))]
    T=[Counter() for _ in range(5)];rows=0;ok=0
    with Pool() as P:
        for r in P.imap_unordered(work,fs):
            if not r or not r[5]: continue
            ok+=1;rows+=r[5]
            for a,b in zip(T,r): a.update(b)
    print('files',ok,'lines',rows)
    for n,c in zip(('ski lists','(skill, own level, card offset, card base, duration, target type)','casts','cards without a cast','bar entries'),T):
        print('==',n)
        for k,v in sorted(c.items(),key=str): print(k,v)
