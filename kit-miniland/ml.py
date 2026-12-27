#!/usr/bin/env python3
"""What happens in a Miniland, counted. Numbers only. usage: ml.py out.txt folder..."""
import sys,re,os,hashlib
from collections import Counter,defaultdict
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ctx
small=lambda x: x if re.fullmatch(r'-?\d{1,5}',x) else ('B' if re.fullmatch(r'-?\d+',x) else 'T')
def norm(p): return ' '.join('.'.join(small(y) for y in x.split('.')) if i else x for i,x in enumerate(p.split(' ')[:26]))
def work(fn):
    R=defaultdict(Counter);me=None;inml=False;own=False;entry=[];last=None;mates={}
    for l in open(fn,encoding='latin1'):
        r=ctx.parse(l)
        if not r: continue
        t,c,p=r;f=p.split(' ')
        if not c and f[0]=='c_info' and len(f)>6: me=f[6]
        if not c and f[0]=='c_map':
            if inml: R['leave_seconds'][round((t-t0)/60)]+=1
            inml=len(f)>2 and f[2]=='20001'
            if inml: t0=t;own=None;entry=[]
        if not c and f[0]=='at': continue
        if not inml: continue
        if c:
            h=f[1] if f[0].isdigit() and len(f)>1 else f[0]
            h=re.sub(r'[^#A-Za-z_$].*','',h)[:14]
            last=(t,h); R['client_headers'][h]+=1; continue
        if f[0]=='mlinfo': own=True; R['mlinfo'][norm(p)]+=1
        if f[0]=='mlinfobr': own=False; R['mlinfobr'][norm(p)]+=1
        if t-t0<3 and f[0] not in('mv','eff','in','cond') : entry.append(f[0])
        elif entry:
            R['entry_own' if own else 'entry_visit'][' '.join(entry)]+=1; entry=[]
        R['server_headers_'+('own' if own else 'visit')][f[0][:16]]+=1
        if f[0]=='in' and len(f)>3 and f[1]=='2': R['in2_'+('own' if own else 'visit')][norm(p)]+=1
        if f[0]=='mv' and f[1]=='2': R['mate_mv_'+('own' if own else 'visit')][f[4]+' '+f[5] if len(f)>5 else '']+=1
        if f[0]=='mv' and f[1]=='3': R['mob_mv'][1]+=1
        if f[0] in('sayi','msgi','infoi','sayi2','msgi2','infoi2','qnai','dlgi','dlgi2','qnai2'): R['lines_'+('own' if own else 'visit')][norm(p)+(' <- '+last[1] if last and t-last[0]<.6 else '')]+=1
        if f[0] in('mlo_info','mlo_mg','mlo_pmg','mlo_rw','mlo_lv','mlo_st','mlpt','mlobj','eff_g','gp','ib','stash_all','eff_ob','mlvisit','stat','rest','cond','ml_info','delay'): R[f[0]][norm(p)]+=1
        if f[0]=='mlobjlst':
            for x in f[1:]:
                q=x.split('.')
                if len(q)>8: R['obj_installed' if q[2]=='1' else 'obj_stored']['.'.join(q[0:1]+q[2:])]+=1
        if f[0]=='mltobj':
            for x in f[1:]: R['mltobj_'+('own' if own else 'visit')][x]+=1
    return R
def main():
    out=sys.argv[1];u=[];seen=set()
    for p in sys.argv[2:]:
        for d,_,fs in os.walk(p):
            for x in fs:
                if x.lower().endswith(('.txt','.log')):
                    n=os.path.join(d,x);h=hashlib.md5(open(n,'rb').read(60000)).hexdigest()
                    if h not in seen: seen.add(h);u.append(n)
    T=defaultdict(Counter);F=Counter()
    with Pool(7) as pool:
        for R in pool.imap_unordered(work,sorted(u,key=os.path.getsize,reverse=True)):
            for k,v in R.items(): T[k]+=v;F[k]+=1
    with open(out,'w') as o:
        o.write('files %d\n'%len(u))
        for k in sorted(T):
            o.write('\n=== %s: %d in %d files\n'%(k,sum(T[k].values()),F[k]))
            for a,n in T[k].most_common(70): o.write('%6d %s\n'%(n,a))
if __name__=='__main__': main()
