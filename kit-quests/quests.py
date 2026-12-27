#!/usr/bin/env python3
"""Quest facts from the recordings. Read-only, numbers only: no names, no player ids. usage: quests.py <outfile> <folder>..."""
import sys,re,os,hashlib
from collections import Counter,defaultdict,deque
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(Client|Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t([RS])\s*\tW\s*\t)(.+)$')
KEYS=('qst','qsti','qr ','lev ','gold ','c_info ','n_run','qt ','sayi','msgi','target','#n_run','fd ','bf ','infoi')
num=lambda x: x if re.fullmatch(r'-?\d{1,7}',x) else '#'
def work(fn):
    A=Counter();B=Counter();T=Counter();O=Counter();D=[];first=None
    lev=deque(maxlen=60);gold=deque(maxlen=60);fd=deque(maxlen=60);cls='?';me=None;held={};pend=[];asks=[];day=0;lt=None;gone=[];boost=set()
    try: fh=open(fn,encoding='latin1')
    except OSError: return A,B,T,O,D
    def at(h,t):
        r=None
        for x in h:
            if x[0]<=t: r=x[1]
        return r
    def flush(now):
        while pend and now-pend[0][0]>1.0:
            t,q,rw,wc=pend.pop(0)
            a,b=at(lev,t-.45),at(lev,t+.9);ga,gb=at(gold,t-.45),at(gold,t+.9)
            d='nolev'
            if a and b:
                dx=lambda i,j,k: b[i]-a[i] if b[j]==a[j] else b[i]-a[i]+a[k]
                d='L%d J%d H%d dxp=%d djob=%d dhero=%d drep=%d max=%d/%d/%d'%(a[0],a[2],a[9],dx(1,0,4),dx(3,2,5),dx(8,9,10),b[6]-a[6],a[4],a[5],a[10])
            A[(q,rw,wc,d,'gold=%s'%(gb-ga if ga is not None and gb is not None else '?'),'cards='+','.join(sorted(boost&{'116','117','119','146','232','393','121','122'})))]+=1
        while asks and now-asks[0][0]>1.0:
            t,k,msgs=asks.pop(0); O[(k,' '.join(msgs[:6]) or 'nothing')]+=1
    for l in fh:
        if not any(k in l for k in KEYS): continue
        m=LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5
        t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
        if lt is not None and lt-t>43200: day+=86400
        lt=t;t+=day;flush(t);c=g[b+4] in('Client','S');f=g[10].split(' ')
        try:
            if c:
                if f[0].isdigit() and len(f)>1: f=f[1:]
                h=f[0].lstrip('#')
                if h=='n_run' or h=='qt': asks.append((t,h+' '+' '.join(num(x) for x in f[1:4 if h=='n_run' else 3]),[]))
                continue
            h=f[0]
            if h=='lev' and len(f)>11: lev.append((t,[int(x) for x in f[1:12]]))
            elif h=='gold': gold.append((t,int(f[1])))
            elif h=='c_info' and len(f)>11: me=f[6];cls=f[11]
            elif h=='bf' and len(f)>4 and f[2]==me:
                q=f[3].split('.')
                if len(q)==3: (boost.discard if q[2]=='0' else boost.add)(q[1])
            elif h=='qr' and len(f)>13:
                w=' '.join(f[1:13]);pend.append((t,f[13],w,cls));D.append((f[13],t))
            elif h in('qstlist','qsti'):
                new={}
                for x in f[1:]:
                    q=x.split('.')
                    if len(q)<6: continue
                    new[q[0]]=q[1]
                    if q[1]!='0' and len(q)>14: B[(q[1],q[2],q[3],'slot '+q[0],'needs '+' '.join(q[j] for j in(5,8,10,12,14)))]+=1
                    if q[6]=='1' and held.get(q[0])==q[1]: 
                        for a in asks: a[2].append('done:'+q[1])
                if h=='qstlist':
                    old=set(held.values());now=set(new.values())
                    for a in asks:
                        for x in now-old: a[2].append('new:'+x)
                    if held is not None and old:
                        for x in now-old:
                            for y,ty in gone:
                                if t-ty<1.5: T[(y,x)]+=1
                            for y in old-now: T[(y,x)]+=1
                        for y in old-now: gone.append((y,t))
                    gone[:]=gone[-6:];held=new
                else: held.update(new)
            elif h in('sayi','msgi','sayi2','msgi2','infoi'):
                i={'sayi':4,'sayi2':4,'msgi':2,'msgi2':2,'infoi':1}[h]
                if len(f)>i:
                    for a in asks: a[2].append(h+':'+num(f[i]))
        except(ValueError,IndexError): continue
    flush(1e12)
    return A,B,T,O,[(q,t) for q,t in D]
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
    A=Counter();B=Counter();T=Counter();O=Counter();E=defaultdict(list)
    u.sort(key=os.path.getsize,reverse=True)
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for n,(a,b,c,o,d) in enumerate(pool.imap(work,u,1)):
            A.update(a);B.update(b);T.update(c);O.update(o);dd=defaultdict(list)
            for q,t in d: dd[q].append(int(t))
            for q,v in dd.items():
                if len(v)>1: E[q].append('f%d:%s'%(n,','.join(map(str,v[:8]))))
    key=lambda k:(int(re.sub(r'\D','',str(k[0])) or 0),str(k))
    with open(sys.argv[1],'w') as o:
        o.write('files %d\n== PAID quest | qr 4x(type data amount) | class | before level job champion, gains, bars | gold | cards *times\n'%len(u))
        for k in sorted(A,key=key): o.write(' | '.join(k)+' *%d\n'%A[k])
        o.write('== HELD quest line type seen\n')
        for k in sorted(B,key=key): o.write(' '.join(k)+' *%d\n'%B[k])
        o.write('== FOLLOW old new\n')
        for k in sorted(T,key=key): o.write('%s>%s *%d\n'%(k+(T[k],)))
        o.write('== ASK packet : answer\n')
        for k in sorted(O): o.write('%s : %s *%d\n'%(k+(O[k],)))
        o.write('== PAID MORE THAN ONCE in one file\n')
        for q,v in sorted(E.items(),key=key): o.write('%s %s\n'%(q,' '.join(v[:6])))
    print(len(u),os.path.getsize(sys.argv[1]))
