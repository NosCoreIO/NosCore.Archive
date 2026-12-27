#!/usr/bin/env python3
"""Every upgrade, bet, sum, perfection and production in the recordings: item before and after, gold, lines. Numbers only.
usage: upg.py <out.tsv> <folder>..."""
import sys,re,os,hashlib
from collections import Counter
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(Client|Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t([RS])\s*\tW\s*\t)(.+)$')
WATCH={'up_gr','pdtse'}
def num(x): return x if re.fullmatch(r'[-\d.]{1,14}',x) else 'T'
def work(fn):
    inv={};gold=None;cur=None;out=[]
    def flush():
        nonlocal cur
        if not cur: return
        t,req,before,g0,lines,slots,g1=cur
        b=' '.join('%s:%s'%(k,v) for k,v in before.items())
        a=' '.join('%s:%s'%(k,v) for k,v in slots.items())
        out.append('\t'.join([req,b,a,str(g1-g0) if g0 is not None and g1 is not None else '?',' '.join(lines)[:260]])); cur=None
    for l in open(fn,encoding='latin1'):
        m=LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5
        t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
        c=g[b+4] in('Client','S');f=g[10].split(' ')
        if cur and (t-cur[0]>2.5 or t<cur[0]): flush()
        if c:
            if f[0].isdigit() and len(f)>1: f=f[1:]
            h=f[0].lstrip('#^')
            if h in WATCH or (h=='guri' and len(f)>1 and f[1] in('204','209','300','306')):
                flush()
                if h=='pdtse' and f[1]!='0': continue
                before={}
                for i in range(1,len(f)-1):
                    k=(f[i],f[i+1])
                    if k in inv and f[i] in('0','1','2'): before['%s/%s'%k]=inv[k]
                cur=[t,' '.join(num(x) for x in [h]+f[1:9]) if h!='guri' else 'guri '+f[1],before,gold,[],{},gold]
            continue
        h=f[0]
        if h=='gold' and len(f)>1 and f[1].isdigit():
            gold=int(f[1])
            if cur: cur[6]=gold
        elif h in('inv','ivn') and len(f)>1:
            for x in f[2:]:
                q=x.split('.')
                if len(q)>1:
                    v=num('.'.join(q[1:6]));
                    if q[1]=='-1': inv.pop((f[1],q[0]),None)
                    else: inv[(f[1],q[0])]=v
                    if cur and h=='ivn': cur[5]['%s/%s'%(f[1],q[0])]=v
        elif cur and h in('msgi','sayi','msgi2','sayi2','pdti','shop_end','shop_cont','zi_suc','eff','modali','infoi','qnai','dlgi','rune_suc','sp_suc'):
            cur[4].append(h+'('+','.join(num(x)[:14] for x in f[1:8] if len(x)<7 or '.' in x)+')')
    flush()
    return out
if __name__=='__main__':
    seen=set();u=[]
    for p in sys.argv[2:]:
        for d,_,fs in os.walk(p):
            for x in fs:
                if x.lower().endswith(('.txt','.log')):
                    fn=os.path.join(d,x)
                    try: q=open(fn,'rb').read(60000)
                    except OSError: continue
                    if len(q)<3000: continue
                    h=hashlib.md5(q).hexdigest()
                    if h not in seen: seen.add(h);u.append(fn)
    T=Counter()
    with Pool(max(2,(os.cpu_count() or 4)-1)) as pool:
        for r in pool.imap_unordered(work,u): T.update(r)
    with open(sys.argv[1],'w',encoding='utf-8') as o:
        for a,b in sorted(T.items()): o.write('%d\t%s\n'%(b,a))
    print(len(u),'files',sum(T.values()),'actions',len(T),'different')
