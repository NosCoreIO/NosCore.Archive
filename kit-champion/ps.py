#!/usr/bin/env python3
"""How a party with champion levels splits a kill. Read-only. Numbers only: no names, no player ids.
usage: ps.py <out file> <folder>..."""
import sys,os,re,hashlib
from collections import Counter,defaultdict
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(Client|Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t([RS])\s*\tW\s*\t)(.+)$')
def work(fn):
    me=None;grp={};mob={};dmg=defaultdict(Counter);kills=[];last=None;cards=set();own=(0,0);rows=Counter();mp=0;sigs=Counter()
    for l in open(fn,encoding='latin1'):
        m=LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5;t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
        if g[b+4] in('Client','S'): continue
        f=g[10].split(' ');h=f[0]
        try:
            if h=='c_info': me=f[6]
            elif h=='at': mp=f[2];mob={};dmg.clear()
            elif h=='pinit':
                grp={}
                for x in f[2:]:
                    q=x.split('|')
                    if q[0]=='1' and len(q)>9: grp[q[1]]=(int(q[3]),int(q[9]))
                if any(v[1] for v in grp.values()) and len(grp)>1: sigs[str(sorted(grp.values()))]+=1
            elif h=='in' and f[1]=='3': mob[f[3]]=f[2]
            elif h=='bf' and f[2]==me:
                q=f[3].split('.')
                if len(q)==3: (cards.discard if q[2]=='0' else cards.add)(q[1])
            elif h=='su' and f[3]=='3' and f[4] in mob:
                if f[1]=='1': dmg[f[4]][f[2]]+=int(f[13])
                if f[11]=='0':
                    kills=[k for k in kills if t-k[0]<1.5]+[(t,mob[f[4]],f[2] if f[1]=='1' else 'x',dict(dmg.pop(f[4],{})))]
            elif h=='lev':
                n=[int(x) for x in f[1:12]]
                if last and n[0]==last[0] and n[2]==last[2] and n[9]==last[9]:
                    dx,dj,dh=n[1]-last[1],n[3]-last[3],n[8]-last[8]
                    ks=[k for k in kills if t-k[0]<.7]
                    if dx>0 and len(ks)==1 and len([k for k in kills if t-k[0]<1.5])==1 and (n[9]>0 or any(v[1] for v in grp.values())):
                        k=ks[0];tot=sum(k[3].values()) or 1
                        others=sorted(v for i,v in grp.items() if i!=me)
                        sh=','.join('%d'%(100*k[3].get(i,0)//tot) for i in [me]+sorted((i for i in grp if i!=me),key=lambda i:grp[i]))
                        fin='me' if k[2]==me else 'party' if k[2] in grp else 'other'
                        rows[(str(mp),k[1],(n[0],n[9]),str(others),fin,sh,dx,dj,dh,'%x'%(hash(tuple(sorted(cards)))&0xffff))]+=1
                    kills=[]
                last=n
        except(ValueError,IndexError): continue
    return rows,sigs
def main():
    seen=set();u=[]
    for p in sys.argv[2:]:
        for d,_,fs in os.walk(p):
            for x in fs:
                if x.lower().endswith(('.txt','.log')):
                    fn=os.path.join(d,x)
                    try:
                        with open(fn,'rb') as z: q=z.read(60000)
                    except OSError: continue
                    k=hashlib.md5(q).hexdigest()
                    if len(q)>=3000 and k not in seen: seen.add(k);u.append(fn)
    print(len(u),'recordings')
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool, open(sys.argv[1],'w') as o:
        for i,(rows,sigs) in enumerate(pool.imap(work,u,1)):
            if not rows: continue
            o.write('# rec %d parties %s\n'%(i,dict(sigs)))
            party={(k[0],k[1]) for k in rows if k[3]!='[]'}
            for k,c in sorted(rows.items(),key=lambda z:(z[0][1],z[0][3])):
                if (k[0],k[1]) in party: o.write('%d|%s|%d\n'%(i,'|'.join(map(str,k)),c))
    print(os.path.getsize(sys.argv[1]))
if __name__=='__main__': main()
