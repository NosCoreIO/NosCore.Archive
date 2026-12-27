#!/usr/bin/env python3
"""Anonymised context. usage: ctx.py out.txt N BEFORE AFTER queries.txt folder...   query line: name TAB s|c TAB regex on the packet"""
import sys,re,os,hashlib,random
from collections import defaultdict
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(Client|Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t([RS])\s*\tW\s*\t)(.+)$')
SKIP=re.compile(r'^(mv|walk|\d+ walk|ptctl|\d+ ptctl|pst|0 0|\d+ 0$|eff \d \d+ (3007|852|5000|825)$)\b')
CHAT=re.compile(r'^(\d+ )?(say|spk|say_p|whisper|btk|\d+ [;:/%!].*|;|:|/)')
def parse(l):
    m=LINE.match(l.rstrip('\r\n '))
    if not m: return None
    g=m.groups();b=0 if g[4] else 5
    return int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0')), g[b+4] in('Client','S'), g[10]
def anon(p,c,lab,me):
    if CHAT.match(p): return p.split(' ')[0]+' (chat)'
    out=[]
    for i,x in enumerate(p.split(' ')[:40]):
        parts=re.split(r'([.^|;])',x)
        o=[]
        for y in parts:
            if y in('.','^','|',';','') or re.fullmatch(r'-?\d{1,5}',y): o.append(y)
            elif re.fullmatch(r'-?\d{6,}',y): o.append('ME' if y==me else lab.setdefault(y,'#%d'%(len(lab)+1)))
            elif i==0 or (i==1 and c): o.append(y if re.fullmatch(r'#?[A-Za-z_][A-Za-z_0-9]{0,15}',y) else 'TXT')
            else: o.append('TXT')
        out.append(''.join(o))
    return ' '.join(out)
def work(a):
    fn,qs,nb,na=a; res=defaultdict(list); cnt=defaultdict(int); buf=[]; pend=[]; me=None
    qs=[(n,s=='c',re.compile(r)) for n,s,r in qs]
    try: fh=open(fn,encoding='latin1')
    except OSError: return res,cnt
    for l in fh:
        r=parse(l)
        if not r: continue
        t,c,p=r
        if p.startswith('c_info '):
            f=p.split(' ')
            if len(f)>6 and f[6].isdigit(): me=f[6]
        for x in pend: 
            if not SKIP.match(p): x[2].append(r)
        while pend and len(pend[0][2])>=na: pend.pop(0)
        for n,qc,rx in qs:
            if qc==c and rx.search(p):
                cnt[n]+=1
                if len(res[n])<4 or cnt[n]%50==0 and len(res[n])<8:
                    x=(me,list(buf[-nb:])+[None,r],[],t); res[n].append(x); pend.append(x)
        if not SKIP.match(p):
            buf.append(r)
            if len(buf)>60: del buf[:20]
    fresh=os.path.getmtime(fn)
    return {n:[(fresh,x[0],x[1],x[2],x[3]) for x in v] for n,v in res.items()},dict(cnt)
def main():
    out,N,nb,na,qf=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
    qs=[l.rstrip('\n').split('\t') for l in open(qf,encoding='utf-8') if l.strip()]
    files=[]
    for p in sys.argv[6:]:
        for d,_,fs in os.walk(p): files+=[os.path.join(d,x) for x in fs if x.lower().endswith(('.txt','.log'))]
    seen=set();u=[]
    for f in sorted(files):
        h=hashlib.md5(open(f,'rb').read(60000)).hexdigest()
        if h not in seen: seen.add(h);u.append(f)
    R=defaultdict(list);C=defaultdict(int);F=defaultdict(int)
    u.sort(key=os.path.getsize,reverse=True)
    with Pool(7) as pool:
        for res,cnt in pool.imap_unordered(work,[(f,qs,nb,na) for f in u]):
            for n,v in res.items(): R[n]+=v
            for n,v in cnt.items(): C[n]+=v;F[n]+=1
    random.seed(1)
    with open(out,'w',encoding='utf-8') as o:
        for n,_,_ in qs:
            v=R[n];random.shuffle(v);v.sort(key=lambda x:-x[0]);pick=v[:N//2]+random.sample(v[N//2:],min(N-N//2,max(0,len(v)-N//2)))
            o.write('\n=== %s: %d times in %d files\n'%(n,C[n],F[n]))
            for fr,me,b,a,t0 in pick:
                lab={};o.write('--\n')
                for r in b+a:
                    if r is None: mark=True;continue
                    t,c,p=r
                    o.write('%s%7d %s %s\n'%('*' if r is b[-1] else ' ',(t-t0)*1000,'C' if c else 's',anon(p,c,lab,me)))
if __name__=='__main__': main()
