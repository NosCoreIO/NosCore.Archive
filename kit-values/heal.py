#!/usr/bin/env python3
"""Share of the maximum HP each landing of a healing card gives the recording's own character. Numbers only.
usage: heal.py <card,card,...> <folder>..."""
import sys,os,hashlib,re
from collections import Counter
from multiprocessing import Pool
import vals
CARDS=sys.argv[1].split(',')
def one(fn):
    c=Counter();me=lv=None;on={};hp=mx=None;last=None
    try: fh=open(fn,encoding='latin1')
    except OSError: return c
    for l in fh:
        if not any(k in l for k in('lev ','stat ','c_info ',' rc ','\trc ','bf ')): continue
        m=vals.LINE.match(l.rstrip('\r\n '))
        if not m: continue
        f=m.groups()[10].split(' ')
        try:
            if f[0]=='c_info': me=f[6]
            elif f[0]=='lev': lv=(int(f[1]),int(f[10]))
            elif f[0]=='stat': hp,mx=int(f[1]),int(f[2])
            elif f[0]=='bf' and f[1]=='1' and f[2]==me:
                q=f[3].split('.')
                if len(q)==3 and q[1] in CARDS:
                    if q[2]=='0': on.pop(q[1],None)
                    else: on[q[1]]=f[4]
            elif f[0]=='rc' and f[1]=='1' and f[2]==me and on and mx:
                full='full' if hp+int(f[3])>=mx else ''
                c[(tuple(sorted(on.items())),lv,round(100*int(f[3])/mx,1),full)]+=1
        except(ValueError,IndexError): continue
    return c
if __name__=='__main__':
    seen=set();u=[]
    for p in sys.argv[2:]:
        for d,_,fs in os.walk(p):
            for x in fs:
                if x.lower().endswith(('.txt','.log')):
                    fn=os.path.join(d,x)
                    try:
                        with open(fn,'rb') as z: q=z.read(60000)
                    except OSError: continue
                    h=hashlib.md5(q).hexdigest()
                    if len(q)>=3000 and h not in seen: seen.add(h);u.append(fn)
    C=Counter()
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for c in pool.imap_unordered(one,sorted(u,key=os.path.getsize,reverse=True),1): C.update(c)
    print('cards on (card, caster level) | own level, champion | percent of max HP | full')
    for k,n in sorted(C.items(),key=str)[:150]: print(' '.join('%s@%s'%x for x in k[0]),'|',k[1],'|',k[2],k[3],'*%d'%n)
