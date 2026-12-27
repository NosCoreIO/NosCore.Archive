#!/usr/bin/env python3
"""What stands around the skill lists. Read-only. Numbers and packet headers only, no names, no player ids.
usage: r12.py <outfile> <folder>..."""
import sys,os,hashlib
from collections import Counter,deque
from multiprocessing import Pool
import vals
def head(c,p):
    f=p.split(' ')
    if c and f[0].isdigit(): f=f[1:]
    return ('>' if c else '')+(f[0] if f and f[0].isidentifier() else '?')
def work(fn):
    try: fh=open(fn,encoding='latin1')
    except OSError: return None
    prev=deque(maxlen=14);sp=job=None;out=[];after=[];spl=None;first={}
    for l in fh:
        m=vals.LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5;c=g[b+4] in('Client','S');p=g[10];f=p.split(' ')
        t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])
        h=head(c,p)
        for a in after: a[1].append(h)
        after=[a for a in after if len(a[1])<8]
        if not c:
            if h=='lev':
                v=(f[1],f[3])
                if v!=job: prev.append('LEV(%s->%s)'%('/'.join(job or ('?',)),'/'.join(v)));job=v
            if h=='ski' and len(f)>3:
                vn=[x.split('|')[0] for x in f[4:]]
                r=[(f[1],f[2],len(vn),job,' '.join(prev)),[]]
                out.append(r);after.append(r)
        if h not in('mv','in','out','su','st','eff','bf','ct','die','drop','?','>ncif','>walk','cond','pst','stat','say','rc','dm'): prev.append(h)
    return [(k,' '.join(a)) for k,a in out]
def found(folders):
    seen=set();u=[]
    for p in folders:
        for d,_,fs in os.walk(p):
            for x in fs:
                if not x.lower().endswith(('.txt','.log')): continue
                fn=os.path.join(d,x)
                try:
                    with open(fn,'rb') as z: q=z.read(60000)
                except OSError: continue
                k=hashlib.md5(q).hexdigest()
                if len(q)>=3000 and k not in seen: seen.add(k);u.append(fn)
    return u
if __name__=='__main__':
    files=found(sys.argv[2:])
    ones=Counter();zero=Counter()
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for r in pool.imap_unordered(work,files):
            for k,a in r or []: (ones if k[0]!='0' else zero)[(k[0],k[1],k[2],'/'.join(k[3] or ('?',)),k[4],a)]+=1
    with open(sys.argv[1],'w') as o:
        for name,c in (('first field not 0',ones),('first field 0, specialist lists',Counter({k:n for k,n in zero.items() if int(k[1])>300}))):
            o.write(name+' %d\n'%sum(c.values()))
            seen=Counter()
            for k,n in c.most_common():
                seen[k[:2]]+=1
                if seen[k[:2]]>(12 if 'not' in name else 2): continue
                o.write('  f%s skill %s list %d level %s | before %s | after %s *%d\n'%(k+(n,)))
