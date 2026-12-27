#!/usr/bin/env python3
"""Counts MP costs and card landings. Numbers only: no names, no player ids.
Also N: my hits on monsters by recording, touched by others, hit before with the same skill.
usage: cc.py <game.json> <out.json> <folder>..."""
import sys,re,os,hashlib,json
from collections import Counter,defaultdict
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(?:Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t(?:R)\s*\tW\s*\t)((?:c_info|at|lev|in|out|die|stat|ct|su|bf|equip|c_mode) .+)$')
G=json.load(open(sys.argv[1]))
MANA={int(c) for c,l in G['BC'].items() if any(b[0] in(1821,1822,12121,12122) for b in l)}
SELF=set(G['BI'])
OWN={v:{str(b[2]) for b in l if b[0]==2511 and b[5]==1} for v,l in G['BM'].items()}
OWNED=set().union(*OWN.values())
MISS={'1','4','7','2','-2'}
W=.35
def work(fn):
    mp=Counter();H=Counter();L=Counter();IH=Counter();IL=Counter();rows=0
    fnid=int(hashlib.md5(fn.encode()).hexdigest()[:4],16)
    me=None;lvl=0;day=0;lt=None;vn={};worn={};mn=mmn=None;drop=None;cards=defaultdict(dict)
    last={};others=set();N=Counter();P=Counter();seen=set();TM=Counter();lb={};lm={};dd={};MV=Counter();mine=None;hitme=None;cast=None;prev=0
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
                me=f[1];keep=cards.get(('1',me),{});vn.clear();cards.clear();cards[('1',me)]=keep;last.clear();lb.clear();lm.clear();mine=hitme=drop=cast=None
            elif h=='lev' and n>1 and f[1].isdigit(): lvl=int(f[1])
            elif h=='equip':
                worn={}
                for x in f[3:]:
                    q=x.split('.')
                    if len(q)>1 and q[0].isdigit() and q[1].isdigit() and q[1] in SELF: worn[int(q[0])]=q[1]
            elif h=='in' and n>6 and f[1] in('2','3'): vn[(f[1],f[3])]=f[2];cards.pop((f[1],f[3]),None);others.discard((f[1],f[3]));seen-={x for x in seen if x[0]==(f[1],f[3])}
            elif h in('out','die') and n>2: cards.pop((f[1],f[2]),None)
            elif h=='stat' and n>4:
                a,mx=int(f[3]),int(f[4])
                drop=(t,mn-a,mx,a) if mx==mmn else None
                mn,mmn=a,mx
            elif h=='ct' and n>7 and f[1]=='1' and f[2]==me:
                act=tuple(sorted(int(i) for i,(s,e) in cards[('1',me)].items() if e>t and i.isdigit() and int(i) in MANA))
                d=drop
                c=d[1] if d and t-d[0]<.06 else None
                if c is not None and c>=0 and d[3]>0: mp[(f[7],act,c,lvl)]+=1
                elif c is None: mp[(f[7],act,'none',lvl)]+=1
                drop=None;cast=(t,f[7])
            elif h=='su' and n>14:
                k=(f[1],f[2]);q=(f[3],f[4]);sk=f[5];miss=f[14] in MISS;alive=f[11]=='1'
                if q==('1',me) and k in vn: lb[k]=(t,sk,miss);MV[(vn[k],'by',sk if sk=='0' else 'skill',int(miss),lvl)]+=1
                if k==('1',me) and q in vn: lm[q]=(t,sk,miss);MV[(vn[q],'to','x',int(miss),lvl)]+=1
                who='me' if k==('1',me) else 'k'+k[0]
                if k[0]!='3' and who!='me': others.add(q)
                to='me' if q==('1',me) else 'k'+q[0]
                if who!='me' and to!='me': 
                    if q in last and last[q][1]!='me': last.pop(q,None)
                    continue
                on={i for i,(s,e) in cards.get(q,{}).items() if e>t}
                hv=(who,sk,to,vn.get(q if who=='me' else k,'0'),lvl)
                land=alive and not miss
                last[q]=(t,who,sk,to,hv,land,on,dict(worn),k)
                H[(who,sk,to,hv[3],lvl,'land' if land else 'miss' if alive else 'dead',0)]+=1
                if who=='me' and to=='k3' and land:
                    fl=(int(q in others),int((q,sk) in seen));seen.add((q,sk));last[q]+=(fl,)
                    N[(fnid,sk,hv[3],lvl)+fl+('#',)]+=1
                    for c in on: N[(fnid,sk,hv[3],lvl)+fl+('on'+c,)]+=1
                if land:
                    for c in on: H[(who,sk,to,hv[3],lvl,'on',c)]+=1
                if who=='me':
                    sec=G['S'].get(sk,[0]*4)[3]
                    first=not(mine and mine[1]==sk and t-mine[0]<.15)
                    con={i for i,(s,e) in cards.get(k,{}).items() if e>t}
                    if first:
                        H[('me',sk,'cast','0',lvl,'cast',0)]+=1
                        for c in con: H[('me',sk,'cast','0',lvl,'on',c)]+=1
                    mine=(t,sk,con)
                    for s,v in worn.items(): IH[(v,s,'hit%d'%sec,to,int(land),lvl,vn.get(q,'0'))]+=1
                else:
                    hitme=(t,sk)
                    for s,v in worn.items(): IH[(v,s,'struck',who,int(land),lvl,hv[3])]+=1
            elif h=='bf' and n>3:
                q=f[3].split('.');k=(f[1],f[2])
                if len(q)!=3: continue
                d=int(q[2]);c=q[1]
                if d==0: cards[k].pop(c,None);continue
                was=c in cards[k] and cards[k][c][1]>t
                cards[k][c]=(t,t+(d/10 if d>0 else 1e6))
                x=last.get(k)
                if x and t-x[0]<W: L[(x[1],x[2],x[3],x[4][3],x[4][4],c,'land' if x[5] else 'no',int(was))]+=1
                if x and len(x)>9 and t-x[0]<W: N[(fnid,x[2],x[4][3],x[4][4])+x[9]+(c if not was else 'r'+c,)]+=1
                if k==('1',me) and not was and c in OWNED:
                    for v_,src in ((lb,'by'),(lm,'to')):
                        z=[(t-u[0],vn.get(m_,'0'),u[1],int(u[2])) for m_,u in v_.items() if t-u[0]<2 and c in OWN.get(vn.get(m_),())]
                        if z: a=min(z);TM[(c,a[1],src,a[2] if src=='by' else 'x',a[3],int(a[0]*10) if a[0]<1 else 10,lvl)]+=1
                    if not any(c in OWN.get(v,()) for v in vn.values()): TM[(c,'0','elsewhere','x',0,0,lvl)]+=1
                if k==('1',me):
                    if mine and t-mine[0]<W: L[('me',mine[1],'cast','0',lvl,c,'cast',int(was))]+=1
                    elif cast and t-cast[0]<W: L[('me',cast[1],'cast','0',lvl,c,'ct',int(was))]+=1
                if x:
                    if t-x[0]<W and x[1]=='me':
                        for s,v in worn.items(): IL[(v,s,'hit',x[3],c,int(was))]+=1
                if k==('1',me):
                    if mine and t-mine[0]<W:
                        for s,v in worn.items(): IL[(v,s,'hit','self',c,int(was))]+=1
                    if hitme and t-hitme[0]<W:
                        for s,v in worn.items(): IL[(v,s,'struck','self',c,int(was))]+=1
                elif hitme and t-hitme[0]<W:
                    for s,v in worn.items(): IL[(v,s,'struck',vn.get(k,'0'),c,int(was))]+=1
        except(ValueError,IndexError): continue
    return rows,mp,H,L,IH,IL,N,TM,MV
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
    R={x:Counter() for x in('mp','H','L','IH','IL','N','TM','MV')};F=defaultdict(set);nf=nr=0
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for i,r in enumerate(pool.imap_unordered(work,u,1)):
            if not r or r[0]<50: continue
            nf+=1;nr+=r[0]
            for k,v in zip(R,r[1:]): R[k].update(v)
            for k in r[1]: F[(k[0],str(k[1]),k[2])].add(i)
    json.dump({**{k:[list(a)+[b] for a,b in c.items()] for k,c in R.items()},'F':[list(k)+[len(v)] for k,v in F.items()]},open(out,'w'),separators=(',',':'))
    print(nf,'files',nr,'lines',os.path.getsize(out)//1024,'KB')
if __name__=='__main__': main()
