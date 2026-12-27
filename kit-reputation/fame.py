#!/usr/bin/env python3
"""Counts what changes reputation and dignity, numbers only. usage: fame.py out.txt folder..."""
import sys,re,os,hashlib
from collections import Counter,defaultdict,deque
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(Client|Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t([RS])\s*\tW\s*\t)(.+)$')
REP={'696','2168'};DIG={'697','698','699','700','702'}
FI=set(sys.argv[2].split(',')) if len(sys.argv)>2 else set()
CTX=('rsfi','raidbf','qsti','qstlist','score','evnt','raidmbf','throw','rboss','die','rlst','bc','ta_close','raid','rsfm','qr','qstack','scr','levelup','compl','levelup')
def num(x): return x if re.fullmatch(r'-?\d{1,7}',x) else 'T'
def work(fn):
    out=Counter();misc=Counter();me=None;lev='?';dq=deque();fd=None;act=(-9,'');cards={};fame=set();hero='?';mp='?';inv={};pend=[]
    try: fh=open(fn,encoding='latin1')
    except OSError: return out,misc
    lt=None;day=0
    for l in fh:
        m=LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5
        t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
        if lt is not None and lt-t>43200: day+=86400
        lt=t;t+=day;c=g[b+4] in('Client','S');f=g[10].split(' ')
        if c:
            if f[0].isdigit() and len(f)>1: f=f[1:]
            h=f[0].lstrip('#')
            if h in('n_run','guri','compl','npc_req','u_i','qt','rstart','pjoin','git'):
                a=h
                if h=='u_i' and len(f)>4: a='use '+inv.get((f[3],f[4]),'?')
                elif h in('n_run','guri','qt'): a=h+' '+' '.join(num(x) for x in f[1:3])
                act=(t,a)
                if h=='compl': misc['c compl']+=1
            continue
        h=f[0]
        if h=='c_info' and len(f)>6: me=f[6]
        elif h=='lev' and len(f)>1:
            lev=f[1]
            if len(f)>9: hero=f[8]+'/'+f[9]
        elif h=='at' and len(f)>2: mp=f[2]
        elif h=='c_map' and len(f)>2: mp=f[2]
        elif h in('inv','ivn') and len(f)>2:
            for x in f[2:]:
                q=x.split('.')
                if len(q)>1: inv[(f[1],q[0])]=num(q[1])
        elif h=='equip':
            fame={i for x in f[3:] for i in [x.split('.')[1] if '.' in x else ''] if i in FI}
        elif h=='bf' and len(f)>3 and f[2]==me:
            q=f[3].split('.')
            if len(q)>2:
                if q[2]=='0': cards.pop(q[1],None)
                else: cards[q[1]]=1
        elif h in('clinit','flinit','kdlinit'):
            misc['%s entries %d ranks'%(h,len(f)-1)]+=1
        elif h=='compl': misc['s compl']+=1
        elif h in('scr','fd') : misc['%s fields %d'%(h,len(f))]+=1
        k=None;amt=None
        if h in('sayi','sayi2','msgi','msgi2'):
            ids=[x for x in f[1:6]]
            i=3 if h.startswith('sayi') else 1
            idd=f[i+1] if h.startswith('sayi') and len(f)>i+1 else (f[2] if len(f)>2 else '')
            if h.startswith('sayi') and idd in REP|DIG: k=idd+' '+f[3];amt=' '.join(num(x) for x in f[5:7])
            elif idd not in REP|DIG: dq.append((t,h[0]+num(idd)))
        elif h in CTX: dq.append((t,h+(' '+num(f[1]) if len(f)>1 and h not in('throw','compl') else '')))
        elif h=='fd' and len(f)>3:
            new=(int(f[1]),int(f[3]));
            if fd:
                a,d=new[0]-fd[0],new[1]-fd[1]
                if a or d: k='FD rep %+d dig %+d'%(a,d) if abs(a)<200000 else 'FD other char';amt='now dig %d icon %s'%(new[1],f[4] if len(f)>4 else '')
            fd=new
        while dq and t-dq[0][0]>1.2: dq.popleft()
        if k:
            pend.append([t,k,amt,lev,hero,mp,(act[1] if t-act[0]<2 else '-'),','.join(sorted(fame)) or '-',Counter(x for _,x in dq),'647' in cards])
        for p in list(pend):
            if t-p[0]>0.6:
                pend.remove(p)
                extra=set(p[8])|{x for tt,x in dq if tt-p[0]<0.6}
                out[' | '.join([p[1],p[2] or '','L'+p[3],'C'+p[4],'map'+num(p[5]),p[6],'fame:'+p[7]+('+card' if p[9] else ''),' '.join(sorted(extra))[:140]])]+=1
    return out,misc
if __name__=='__main__':
    seen=set();u=[]
    for p in sys.argv[3:]:
        for d,_,fs in os.walk(p):
            for x in fs:
                if x.lower().endswith(('.txt','.log')):
                    f=os.path.join(d,x);h=hashlib.md5(open(f,'rb').read(60000)).hexdigest()
                    if h not in seen: seen.add(h);u.append(f)
    O=Counter();M=Counter()
    with Pool(6) as pool:
        for a,b in pool.imap_unordered(work,sorted(u,key=os.path.getsize,reverse=True)): O+=a;M+=b
    with open(sys.argv[1],'w') as o:
        o.write('files %d\n'%len(u))
        for k,v in M.most_common(60): o.write('M %5d %s\n'%(v,k))
        for k,v in sorted(O.items()): o.write('%5d %s\n'%(v,k))
