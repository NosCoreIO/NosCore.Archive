#!/usr/bin/env python3
"""Maximum HP/MP against the cards held, for the recording's own character and partners. Read-only. Numbers only.
usage: r9b.py <outfile> <folder>..."""
import sys,os,hashlib,re
from collections import Counter,defaultdict
from multiprocessing import Pool
import vals
def work(fn):
    own=Counter();part=Counter();cards=defaultdict(set);me=cls=lv=hero=None;last=None;chg=[];state=None;kind={}
    try: fh=open(fn,encoding='latin1')
    except OSError: return own,part
    for l in fh:
        if not any(k in l for k in(' bf ','\tbf ','stat ','c_info ','lev ','sc_n ','equip ','ivn ','pinit')): continue
        m=vals.LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5;t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'));f=g[10].split(' ')
        if g[b+4] in('Client','S'): continue
        try:
            h=f[0]
            if h=='c_info': me=f[6];cls=f[11] if len(f)>11 else '?'
            elif h=='lev': lv,hero=f[1],f[10]
            elif h=='equip': chg.append((t,'equip'))
            elif h=='bf':
                q=f[3].split('.')
                if len(q)==3:
                    s=cards[(f[1],f[2])]
                    if q[2]=='0':
                        if q[1] in s: s.discard(q[1]);x='-'+q[1]
                        else: x='?-'+q[1]
                    elif q[1] in s: x=None
                    else: s.add(q[1]);x='+'+q[1]
                    if x and f[1]=='1' and f[2]==me: chg.append((t,x))
            elif h=='stat' and me:
                s=(int(f[2]),int(f[4]));chg=[x for x in chg if t-x[0]<1.2]
                if state and s!=state and len(chg)==1 and chg[0][1][0] in '+-' : own[(cls,lv,hero,chg[0][1],state[0],s[0],state[1],s[1])]+=1
                if state and s!=state: chg=[]
                state=s
            elif h=='sc_n' and len(f)>38:
                k=(f[2],f[4],f[32],f[34],' '.join(f[7:11]),' '.join(f[21:26]+f[27:31]),f[38],','.join(sorted(cards[('2',f[3])],key=int)),','.join(sorted(cards[('1',me)],key=int)) if f[2] not in('317','318','319') else '')
                part[k]+=1
        except(ValueError,IndexError): continue
    return own,part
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
    A=Counter();B=Counter()
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for a,b in pool.imap_unordered(work,sorted(u,key=os.path.getsize,reverse=True),1): A.update(a);B.update(b)
    G=defaultdict(Counter)
    for (c,l,h,x,h0,h1,m0,m1),n in A.items(): G[x.lstrip('+-?')][(c,l,h,x[0],h0,h1,m0,m1)]+=n
    with open(sys.argv[1],'w') as o:
        o.write('own character, one card starting (+) or ending (-): card | class level champion sign hp>hp mp>mp *times (up to 12 rows a card)\n')
        for x,c in sorted(G.items(),key=lambda z:int(z[0])): o.write('%s | %s\n'%(x,' ; '.join('%s %s %s %s %d>%d %d>%d *%d'%(k+(n,)) for k,n in c.most_common(12))))
        o.write('\npartners: kind level | hp mp | gear | close dodge dist ddodge magic fire water light dark | morph | own cards | owner cards *times\n')
        R=[(k,n) for k,n in B.items() if k[7] or k[0] not in('317','318','319')]
        for k,n in sorted(R): o.write('%s %s | %s %s | %s | %s | %s | %s | %s *%d\n'%(k+(n,)))
    print(os.path.getsize(sys.argv[1]))
