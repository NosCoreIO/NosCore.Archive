#!/usr/bin/env python3
"""The Act 6.1 camps and the temple portal over time, numbers only. usage: q5.py out.txt folder..."""
import sys,os,hashlib,re
from collections import Counter,defaultdict
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ctx import parse
IDS={'2198','2220','2233','2238','2239','2240','2241','2246','2263','2264','2265','2266','2267','2268','2269','2270','2271','2272','2273'}
AT={'msgi':(1,2),'msgi2':(1,2),'sayi':(3,4),'sayi2':(3,4),'infoi':(None,1),'infoi2':(None,1),'qnai':(None,2),'qnai2':(None,2),'modali':(1,2)}
num=lambda x:x if re.fullmatch(r'-?\d{1,5}',x) else ('#' if re.fullmatch(r'\d+',x) else 'TXT')
def hms(t): t=int(t)%86400; return '%02d:%02d:%02d'%(t//3600,t//60%60,t%60)
def work(fn):
    L=[];mp='?';a6=None;kills=mykills=0;me=None;ch='?';opened=None;use='';tuse=-99;n=0;day=0;lt=None
    for l in open(fn,encoding='latin1'):
        r=parse(l)
        if not r: continue
        t,c,p=r
        if lt is not None and lt-t>43200: day+=86400
        lt=t;t+=day;f=p.split(' ');h=f[0]
        try:
            if c:
                g=[x.lstrip('#') for x in (f[1:] if f[0].isdigit() else f)]
                if g and g[0] in('u_i','preq','n_run','guri'): use=' '.join([g[0]]+[num(x) for x in g[1:6]]);tuse=t
                continue
            if h=='c_info': me=f[6]
            elif h=='at':
                if mp!=f[2]: L.append((t,'map %s -> %s%s'%(mp,f[2],' after '+use if t-tuse<3 else '')))
                mp=f[2]
            elif h=='su' and len(f)>12 and f[3]=='3' and f[11]=='0': kills+=1;mykills+=f[2]==me
            elif h=='act6' and len(f)>9:
                k=(f[3],f[4],f[7],f[8])
                if k!=a6:
                    L.append((t,'act6 %s on %s, kills seen since the last change %d, own %d'%(' '.join(num(x) for x in f[1:11]),mp,kills,mykills)));a6=k;kills=mykills=0
            elif h in AT:
                w,i=AT[h]
                for j in(i,i+1):
                    if len(f)>j and f[j] in IDS and (h[:4]!='sayi' or f[i] in IDS or not f[i].isdigit()):
                        who='' if h[:4]!='sayi' else ' from %s'%f[1]
                        L.append((t,'%s%s %s %s on %s%s'%(h,who,f[w] if w else '-',' '.join(num(x) for x in f[j:j+6]),mp,' after '+use if t-tuse<1.5 else '')));break
                else: continue
                opened=t
            elif h=='gp' and opened and t-opened<8: L.append((t,'gp '+' '.join(num(x) for x in f[1:])+' on '+mp))
        except (IndexError,ValueError): pass
    keep=[]
    # map moves only near a line of the camps or the temple
    marks=[t for t,x in L if not x.startswith('map') and not x.startswith('act6')]
    import bisect
    for t,x in L:
        if x.startswith('map'):
            i=bisect.bisect(marks,t)
            if not any(abs(t-m)<120 for m in marks[max(0,i-1):i+1]): continue
        keep.append((t,x))
    return keep
if __name__=='__main__':
    fs=[os.path.join(d,x) for p in sys.argv[2:] for d,_,n in os.walk(p) for x in n if x.lower().endswith(('.txt','.log'))]
    best={}
    for x in sorted(fs):
        k=hashlib.md5(open(x,'rb').read(60000)).hexdigest()
        if k not in best or os.path.getsize(x)>os.path.getsize(best[k]): best[k]=x
    F=sorted(best.values(),key=os.path.getmtime)
    with Pool(7) as p: R=p.map(work,F)
    shape=Counter();gaps=defaultdict(Counter)
    with open(sys.argv[1],'w') as o:
        for k,keep in enumerate(R):
            last={}
            for t,x in keep:
                if x.startswith(('map','act6','gp')): continue
                q=re.sub(r' on \S+.*','',x);shape[q]+=1
                for a,b in last.items():
                    if t-b<7300: gaps[a+' -> '+q][round((t-b)/5)*5]+=1
                last={q:t}
        o.write('## shapes\n'+'\n'.join('%s:%d'%x for x in shape.most_common(80))+'\n## seconds from one line to the next, most common\n')
        for a,c in sorted(gaps.items()): o.write('%s: %s\n'%(a,' '.join('%d:%d'%x for x in c.most_common(10))))
        for k,keep in enumerate(R):
            if keep and any(not x.startswith('map') for _,x in keep):
                o.write('## recording %d, %d lines\n'%(k,len(keep)))
                for t,x in keep[:400]: o.write('%s %s\n'%(hms(t),x))
