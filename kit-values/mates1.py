#!/usr/bin/env python3
"""Pets and partners in recordings. Read-only. Numbers only: no names, no player ids.  usage: mates1.py <out.txt> <folder>...
A: partners beyond the third place and what they wear. B: companions that lost a share of their HP to skill 451: everything known about them.
C: levels, loyalty and slots. D: what follows each pet/partner action of the client (packet heads and message numbers only)."""
import sys,re,os,hashlib
from collections import Counter,defaultdict
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(Client|Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t([RS])\s*\tW\s*\t)(.+)$')
num=re.compile(r'-?\d{1,6}$')
def small(x): return x if num.match(x) and len(x)<6 else ('@' if x=='@' else 'B' if x.lstrip('-').isdigit() else '.'.join(small(y) for y in x.split('.')) if '.' in x else '*')
def work(fn):
    A=Counter();B=[];C=Counter();D=Counter()
    ents={};players={};me=None;cards=defaultdict(dict);mx=defaultdict(list);pend={};hitk={};sts=defaultdict(set);own={};last=None;bag={}
    try: fh=open(fn,encoding='latin1')
    except OSError: return None
    for l in fh:
        m=LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5;t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
        c=g[b+4] in('Client','S');p=g[10];f=p.split(' ')
        try:
            if c:
                if f[0].isdigit() and len(f)>1: f=f[1:]
                if len(f)==1 and '^' in f[0]: f=f[0].split('^')
                h=f[0].lstrip('#');key=None
                if h=='wear' and len(f)>3 and f[3]!='0' or h=='remove' and len(f)>2 and f[2]!='0' or h=='wear_pc': key=' '.join([h]+[small(x) for x in f[1:]])
                elif h=='n_run' and f[1]=='4': key='n_run 4 '+f[2]
                elif h in('ps_op','psl','u_ps','u_pet'): key=h+(' '+' '.join(small(x) for x in f[1:]) if h=='ps_op' else '')
                elif h=='u_i' and len(f)>5 and (f[1]=='2' or f[3:5] and bag.get((f[3],f[4])) in('285','286','8570','2089','2329','5130','5856')): key='u_i on %s item %s mode %s'%(f[1],bag.get((f[3],f[4]),'?'),f[5])
                elif h=='guri' and f[1]=='4' and len(f)>4 and f[2]=='1': key='rename'
                if key: last=(t,key,[])
                continue
            h=f[0]
            if last:
                if t-last[0]>1.2: D[(last[1],' ; '.join(last[2][:14]))]+=1;last=None
                elif h in('msgi','sayi','qnai','infoi','modali','delay','pdelay','sc_n','sc_p','p_clear','pinit','in','out','petski','pski','dpski','psd','ctl','eff','c_mode','ivn','cond','guri','pst','bf','rest','cancel','sayi2','msgi2'):
                    a=h
                    if h in('msgi','infoi','modali'): a+=' '+' '.join(small(x) for x in f[1:6])
                    elif h=='sayi': a+=' '+' '.join(small(x) for x in f[3:7])
                    elif h in('delay','pdelay','qnai'): a+=' '+f[1]+' '+f[2].split('^')[0]
                    elif h in('in','out'): 
                        if f[1]!='2': a=''
                    elif h=='eff': a='eff %s %s'%(f[1],f[3])
                    elif h in('petski','dpski','psd'): a=p
                    if h in('pst','cond','rest','bf') : a=''
                    if a: last[2].append(a)
            if h=='c_info': me=f[6]
            elif h in('inv','ivn'):
                for x in f[2:]:
                    q=x.split('.')
                    if len(q)>1: bag[(f[1],q[0])]=q[1]
            elif h=='sc_n':
                own[f[3]]=('partner',f[2],f[4])
                if int(f[1])>2: A[('sc_n place %s kind %s level %s gear %s | %s'%(f[1],f[2],f[4],' '.join(f[7:11]),' '.join(small(x) for x in f[31:46])))]+=1
            elif h=='sc_p':
                own[f[3]]=('pet',f[2],f[4])
                if f[2] in('1614','1693'): C['sc_p '+' '.join(small(x) if i!=31 else '*' for i,x in enumerate(f) if i!=3)]+=1
            elif h=='sc_p_stc': C[p]+=1
            elif h=='in' and f[1]=='2' and len(f)>12: ents[f[3]]=(f[2],f[12],f[7])
            elif h=='in' and f[1]=='1' and len(f)>14: players[f[4]]=[small(x) for x in f[8:40]]
            elif h=='bf':
                q=f[3].split('.')
                if len(q)>2:
                    if q[2]=='0': cards[f[2]].pop(q[1],None)
                    else: cards[f[2]][q[1]]=1
            elif h=='st' and len(f)>8: sts[f[2]].add(' '.join(f[3:11])+' cards '+' '.join(x.split('.')[0] for x in f[11:]))
            elif h=='su' and f[3]=='2' and len(f)>17:
                v=int(f[17])
                if not mx[f[4]] or mx[f[4]][-1][1]!=v: mx[f[4]].append((round(t),v))
                if f[5]=='451': pend[f[4]]=v
            elif h=='dm' and f[1]=='2' and f[2] in pend:
                v=pend.pop(f[2]);d=int(f[3])
                if d: hitk.setdefault(f[2],[]).append((round(t),v,d,'%.3f'%(v/d)))
        except(ValueError,IndexError): continue
    for i,h in hitk.items():
        k,o,_=ents.get(i,('?','?','?'))
        B.append(' | '.join(['kind %s%s'%(k,' OWN '+' '.join(own[i]) if i in own else ''),'blows(t,max,taken,ratio) %s'%h,'max over time %s'%mx[i][:40],'cards %s'%sorted(cards[i]),'st %s'%sorted(sts[i])[:6],
          'owner %s look %s cards %s st %s'%('ME' if o==me else 'other',' '.join(players.get(o,[])),sorted(cards[o])[:30],sorted(sts[o])[:4]),
          'its owner also has %s'%sorted(e[0] for j,e in ents.items() if e[1]==o and j!=i)]))
    return A,B,C,D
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
                    h=hashlib.md5(q).hexdigest()
                    if len(q)>=3000 and h not in seen: seen.add(h);u.append(fn)
    A=Counter();B=[];C=Counter();D=Counter();n=0
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for r in pool.imap_unordered(work,sorted(u,key=os.path.getsize,reverse=True),1):
            if r: n+=1;A.update(r[0]);B+=r[1];C.update(r[2]);D.update(r[3])
    L=['%d recordings'%n,'','== A partners beyond the third place']+['%s *%d'%k for k in sorted(A.items())[:120]]
    L+=['','== B share of skill 451']+sorted(set(B))
    L+=['','== C']+['%s *%d'%k for k in sorted(C.items())[:150]]
    L+=['','== D client action: answers within 1.2 s']
    by=defaultdict(Counter)
    for (a,b),v in D.items(): by[a][b]+=v
    for a,k in sorted(by.items()):
        L.append('%s  *%d'%(a,sum(k.values())));L+=['     %d: %s'%(v,s[:330]) for s,v in k.most_common(4)]
    open(sys.argv[1],'w').write('\n'.join(L)+'\n');print(n,'recordings',len(L),'lines')
if __name__=='__main__': main()
