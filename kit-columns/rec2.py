#!/usr/bin/env python3
"""Who a skill's card lines land on, the cooldown each cast announces, and looks monsters switch to.
Numbers only: no names, no player ids.  usage: rec2.py <game.json> - <folder>...  prints short tables only."""
import sys,re,os,hashlib,json
from collections import Counter,defaultdict
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(?:Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t(?:R)\s*\tW\s*\t)((?:c_info|at|lev|in|out|die|ct|su|bf|c_mode|st) .+)$')
G=json.load(open(sys.argv[1]))
T={k:{str(r[0]) for r in v} for k,v in G['T'].items()}
CO={str(c) for c in G['CO']}
MISS={'1','4','7','2','-2'}
W=.35
def work(fn):
    H=Counter();L=Counter();Z=Counter();fi=hashlib.md5(fn.encode()).hexdigest()[:4];CD=Counter();CM=Counter();rows=0
    me=None;lvl=0;day=0;lt=None;vn={};cards=defaultdict(dict);cast={};hits={}
    try: fh=open(fn,encoding='latin1')
    except OSError: return None
    for l in fh:
        m=LINE.match(l.rstrip('\r\n '))
        if not m: continue
        try:
            g=m.groups();b=0 if g[0] else 4
            t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
            if lt is not None and lt-t>43200: day+=86400
            lt=t;t+=day;f=g[8].split(' ');h=f[0];n=len(f);rows+=1
            if h=='c_info' and n>6 and f[6].isdigit(): me=f[6]
            elif h=='at' and n>4:
                me=f[1];keep=cards.get(('1',me),{});vn.clear();cards.clear();cards[('1',me)]=keep;cast.clear();hits.clear()
            elif h=='lev' and n>1 and f[1].isdigit(): lvl=int(f[1])
            elif h=='in' and n>6 and f[1] in('2','3'): vn[(f[1],f[3])]=f[2];cards.pop((f[1],f[3]),None)
            elif h in('out','die') and n>2: cards.pop((f[1],f[2]),None)
            elif h=='c_mode' and n>3 and f[1]=='3': CM[(vn.get(('3',f[2]),'0'),f[3])]+=1
            elif h=='ct' and n>7: cast[(f[1],f[2],f[7])]=(t,(f[3],f[4]))
            elif h=='su' and n>14:
                k=(f[1],f[2]);q=(f[3],f[4]);sk=f[5];mine=k==('1',me)
                if mine: CD[(sk,f[6],'.'.join(sorted((i for i,(s,e) in cards[k].items() if e>t and i in CO),key=int)),lvl)]+=1
                if sk not in T: continue
                c=cast.get(k+(sk,));main=c[1] if c and t-c[0]<12 else None
                role='caster' if q==k else 'nocast' if main is None else 'main' if q==main else 'other'
                who='me' if mine else 'k'+k[0]
                land=f[11]=='1' and f[14] not in MISS
                to='me' if q==('1',me) else 'k'+q[0]
                first=not(hits.get(k) and hits[k][1]==sk and t-hits[k][0]<.15)
                if first:
                    if who=='me' or who!='k1': H[(sk,who,'cast','')]+=1
                    hits[k]=[t,sk,{}]
                hits[k][2][q]=(role,to,land)
                if to=='me' and who=='k3' and land:
                    for c in T[sk]:
                        if not(c in cards[q] and cards[q][c][1]>t): Z[(fi,lvl,vn.get(('3',k[1]),'0'),sk,c,role,'hit')]+=1
                if who=='me' or to=='me': H[(sk,who,role+('+' if land else '-'),to)]+=1
            elif h=='bf' and n>3:
                q=f[3].split('.');k=(f[1],f[2])
                if len(q)!=3: continue
                d=int(q[2]);c=q[1]
                if d==0: cards[k].pop(c,None);continue
                was=c in cards[k] and cards[k][c][1]>t
                if k==('1',me) and not was: Z[(fi,lvl,'','',c,'','got')]+=1
                cards[k][c]=(t,t+(d/10 if d>0 else 1e6))
                for a,(u,sk,vs) in hits.items():
                    if t-u>=W or c not in T[sk]: continue
                    who='me' if a==('1',me) else 'k'+a[0]
                    if k==a: L[(sk,who,'caster','me' if k==('1',me) else 'k'+k[0],c,int(was))]+=1
                    if k==('1',me) and who=='k3' and k in vs and vs[k][2] and not was: Z[(fi,lvl,vn.get(('3',a[1]),'0'),sk,c,vs[k][0],'land')]+=1
                    if k in vs: L[(sk,who,vs[k][0]+('+' if vs[k][2] else '-'),vs[k][1],c,int(was))]+=1
        except(ValueError,IndexError): continue
    return rows,Z
def main():
    out=sys.argv[2];seen=set();u=[]
    for p in sys.argv[3:]:
        for d,_,fs in os.walk(p):
            for x in fs:
                if x.lower().endswith(('.txt','.log')):
                    fn=os.path.join(d,x)
                    try:
                        with open(fn,'rb') as z: q=z.read(60000)
                    except OSError: continue
                    if len(q)<3000: continue
                    h=hashlib.md5(q).hexdigest()
                    if h not in seen: seen.add(h);u.append(fn)
    u.sort(key=os.path.getsize,reverse=True)
    R={x:Counter() for x in('Z',)};nf=nr=0
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for r in pool.imap_unordered(work,u,1):
            if not r or r[0]<50: continue
            nf+=1;nr+=r[0]
            for k,v in zip(R,r[1:]): R[k].update(v)
    show(R['Z']);print(nf,'files',nr,'lines')
def show(Z):
    V={(k,str(r[0])):(r[2],r[1]) for k,v in G['T'].items() for r in v}
    A={};per={};got={}
    for (fi,lv,m,sk,c,role,w),n in Z.items():
        if w=='got': got[c]=got.get(c,0)+n;continue
        v,ch=V[sk,c];i=0 if w=='hit' else 1
        A.setdefault((v,sk,c,ch,role),[0,0])[i]+=n
        x=per.setdefault((v,lv//10*10),[0,0,0.]);x[i]+=n
        if not i: x[2]+=n*ch/100
    print('VALUE level10s | fresh hits, landed, expected')
    for k,(a,b,e) in sorted(per.items()): print(*k,'|',a,b,round(e,1))
    print('value skill card chance role | fresh hits, landed | times I got the card from anything')
    for k,(a,b) in sorted(A.items(),key=lambda x:(x[0][0],-x[1][0])):
        if a>4: print(*k,'|',a,b,'|',got.get(k[2],0))
    print('SAME RECORDING, same level: value1or4 hits/landed/expected against value3')
    F={}
    for (fi,lv,m,sk,c,role,w),n in Z.items():
        if w=='got': continue
        v,ch=V[sk,c];g=0 if v in(1,4) else 3 if v==3 else -1
        if g<0: continue
        x=F.setdefault((fi,lv),[0,0,0.,0,0,0.]);x[g+(w!='hit')]+=n
        if w=='hit': x[g+2]+=n*ch/100
    for k,x in sorted(F.items(),key=lambda x:-min(x[1][2],x[1][5]))[:25]:
        if x[0] and x[3]: print(*k,'|',x[0],x[1],round(x[2],1),'|',x[3],x[4],round(x[5],1))
if __name__=='__main__': main()
