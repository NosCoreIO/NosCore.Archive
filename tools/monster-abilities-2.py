# usage: python monabil.py <monster.dat> <Skill.dat> <Card.dat> <out.txt> <capture files...>
# Aggregate counts only: no names, no ids in the output.
import sys,re,collections,json,os
def blocks(f):
    cur=None
    for l in open(f,encoding='latin-1').read().replace('\r','').split('\n'):
        t=l.split('\t')
        if len(t)<2: continue
        if t[1]=='VNUM':
            if cur: yield cur
            cur=collections.defaultdict(list)
        if cur is not None: cur[t[1]].append(t[1:])
    if cur: yield cur
M={int(b['VNUM'][0][1]):b for b in blocks(sys.argv[1])}
S={int(b['VNUM'][0][1]):b for b in blocks(sys.argv[2])}
C={int(b['VNUM'][0][1]):b for b in blocks(sys.argv[3])}
def groups(row,n):
    r=row[1:]
    for i in range(n):
        g=[int(x) for x in r[i*5:i*5+5]]
        if len(g)==5 and g[0]>0: yield g
onhit={};resist={};summ={};drops={}
for v,b in M.items():
    G=[(0,g) for g in groups(b['BASIC'][0],10)]+[(1,g) for g in groups(b['CARD'][0],4)]
    onhit[v]=[(g[1]//4,g[2]//4,g[4]) for s,g in G if s==0 and g[0]==25 and g[3]==0]
    resist[v]=[(g[3],abs(int(g[1]/4)),g[2]//4) for s,g in G if g[0]==45 and g[1]<0]
    w=set(g[2]//4 for s,g in G if g[0] in(26,38,59,77,104) and g[2]>0)
    for g in groups(b['MODE'][0],4):
        if g[0]==26: w.add(g[2]//4)
    summ[v]=w
    r=b['ITEM'][0][1:]; d={}
    for i in range(0,len(r)-2,3):
        if int(r[i])>0 and int(r[i+2])>0: d[int(r[i])]=d.get(int(r[i]),0)+int(r[i+1])
    drops[v]=d
skc={}
for v,b in S.items():
    skc[v]=[(int(x[4])//4,int(x[5])//4,int(x[6])) for x in b['BASIC'] if len(x)>6 and x[2]=='25' and x[3]=='0' and int(x[4])>0]
clv={v:int(b['GROUP'][0][2]) for v,b in C.items()}
cty={v:b['STYLE'][0][2] for v,b in C.items()}
L1=re.compile(r'^\[(\d+):(\d+):([\d.]+)\] \[World\] \[Server\] (.*)$')
L2=re.compile(r'^(\S+)\tR\t\S*\t(.*)$')
T2=re.compile(r'(\d+):(\d+):([\d.]+)')
def rd(f):
    day=0;last=0
    for l in open(f,encoding='utf-8',errors='ignore'):
        l=l.rstrip('\r\n')
        m=L1.match(l)
        if m: h,mi,s,p=m.groups()
        else:
            m=L2.match(l)
            if not m: continue
            q=T2.search(m.group(1))
            if not q: continue
            h,mi,s=q.groups(); p=m.group(2)
        t=int(h)*3600+int(mi)*60+float(s)
        if t+day<last-40000: day+=86400
        last=t+day
        yield t+day,p.split(' ')

ty={'P':0}
sumv={v:w for v,w in summ.items() if w and any(g[0]==26 for g in groups(M[v]['BASIC'][0],10))}
hist=collections.defaultdict(collections.Counter);ctx=collections.defaultdict(list)
par=collections.defaultdict(lambda:[0,0,0]) # attacks, hits taken landed, misses taken
sk=collections.defaultdict(lambda:[0,0])
mate=collections.Counter();mctx=[]
eff=collections.defaultdict(lambda:[0,0.0,0]) # vnum -> n826, n824
seenv=collections.Counter();present=collections.Counter()
def bk(d): return '<0.15' if d<.15 else '<0.6' if d<.6 else '<1.5' if d<1.5 else '<5' if d<5 else 'more'
for f in sys.argv[5:]:
    try: P=list(rd(f))
    except Exception: continue
    vn={};pos={};me=None;la={};lh={};lm={};dead=[];got={};mates=set();lct={}
    for i,(t,k) in enumerate(P):
        try:
            h=k[0]
            if h=='at': me=k[1];vn={};pos={};la={};lh={};lm={};dead=[];got={}
            elif h=='in' and k[1]=='3':
                v=int(k[2]);i3=k[3];new=i3 not in vn;vn[i3]=v;pos[i3]=(int(k[4]),int(k[5]));seenv[v]+=1
                if new:
                    best=None
                    for ci,cv in vn.items():
                        if ci!=i3 and v in sumv.get(cv,()) and abs(pos[ci][0]-pos[i3][0])<=6 and abs(pos[ci][1]-pos[i3][1])<=6:
                            q=min((t-la.get(ci,-1e9),'attack'),(t-lh.get(ci,-1e9),'hit'),(t-lm.get(ci,-1e9),'missedhit'),(t-lct.get(ci,-1e9),'cast'))
                            if best is None or q<best[0]: best=(q,cv,ci)
                    dd=[(t-td) for td,dv in dead if v in sumv.get(dv,())]
                    if best or dd:
                        cv=best[1] if best else -1
                        lab=(best[0][1]+bk(best[0][0])) if best and best[0][0]<1e8 else 'none'
                        if dd and min(dd)<1.5: lab+='/death'+bk(min(dd))
                        hist[(cv,v)][lab]+=1
                        if best and lab not in('none',) and len(ctx[(cv,v)])<4:
                            out=[]
                            for t2,q in P[max(0,i-80):i+30]:
                                if -1.6<t2-t<0.8 and (best[2] in q[1:6] or i3 in q[1:6]): out.append('%.2f '%(t2-t)+' '.join('PARENT' if z==best[2] else 'CHILD' if z==i3 else('id' if len(z)>5 else z) for z in q[:18]))
                            ctx[(cv,v)].append(out)
            elif h=='mv' and k[1]=='3': pos[k[2]]=(int(k[3]),int(k[4]))
            elif h=='ct' and k[1]=='3': lct[k[2]]=t
            elif h=='su' and len(k)>14:
                a,aid,tt,tid,s,al=k[1],k[2],k[3],k[4],int(k[5]),k[11];ok=int(k[13])>0
                if a=='3' and aid in vn: la[aid]=t;par[vn[aid]][0]+=1
                if tt=='3' and tid in vn:
                    v=vn[tid]
                    if ok: lh[tid]=t;par[v][1]+=1
                    else: lm[tid]=t;par[v][2]+=1
                    if al=='0': dead.append((t,v));dead=dead[-10:]
                    if a=='1' and aid==me and ok and al=='1' and s in skc:
                        for p,c,tg in skc[s]:
                            if cty.get(c)!='2' or tg==2 or t-got.get((tid,c),-1e9)<20: continue
                            l=0
                            for t2,q in P[max(0,i-12):i+25]:
                                if -0.05<t2-t<0.35 and q[0]=='bf' and q[1]=='3' and q[2]==tid:
                                    b=q[3].split('.')
                                    if int(b[1])==c and b[2]!='0': l=1
                            gone=any(q[0]=='su' and q[4]==tid and q[11]=='0' for t2,q in P[i+1:i+15] if t2-t<.2 and len(q)>11)
                            if gone and not l: continue
                            e=sk[(p,c,v)];e[0]+=1;e[1]+=l
                            if l: got[(tid,c)]=t
                if a=='3' and tt=='2' and aid in vn and ok:
                    v=vn[aid];cs=[c for c in onhit.get(v,()) if c[2]!=2]
                    st=[q for t2,q in P[max(0,i-8):i+8] if abs(t2-t)<.15 and q[0]=='cond' and q[1]=='2' and q[2]==tid and (q[3]=='1' or q[4]=='1')]
                    if st:
                        mate[('cond',v,s,tuple(c[1] for c in cs))]+=1
                        if len(mctx)<12:
                            out=[]
                            for t2,q in P[max(0,i-60):i+80]:
                                if -1<t2-t<3 and tid in q[1:5] and q[0]!='mv': out.append('%.2f '%(t2-t)+' '.join('MATE' if z==tid else 'MON' if z==aid else('id' if len(z)>5 else z) for z in q[:17]))
                            mctx.append((v,out))
                    mate[('hits',v,s,tuple(c[1] for c in cs))]+=1
            elif h=='bf' and k[1]=='2':
                b=k[3].split('.');mate[('bf',int(b[1]),cty.get(int(b[1])))]+=1
            elif h=='eff' and k[1]=='3' and k[2] in vn and k[3] in('824','826'): eff[vn[k[2]]][0 if k[3]=='826' else 1]+=1
        except (ValueError,IndexError): continue
o=open(sys.argv[4],'w')
def w(*a): print(*a,file=o)
w('## A summons: parent child {what the parent did last before}; parent attacks/hits taken/misses taken')
for (p,c),x in sorted(hist.items()): w(p,c,dict(x),par[p])
w('## A context')
for k,l in ctx.items():
    for x in l:
        w(k)
        for y in x: w('  ',y)
w('## B player cards: pct card monster:landed/tries ...')
g=collections.defaultdict(list)
for (p,c,v),(a,b) in sk.items(): g[(p,c)].append((v,b,a))
for k in sorted(g): w(*k,' '.join('%d:%d/%d'%x for x in sorted(g[k])))
w('## C mates: cond with a hit / hits, by monster skill cards')
for k,n in mate.items():
    if k[0]=='cond': w(k[1:],n,'of',mate[('hits',)+k[1:]])
w('bf on mates',{k[1:]:n for k,n in mate.items() if k[0]=='bf'})
for v,x in mctx:
    w(v)
    for y in x: w('  ',y)
w('## D eff vnum:n826,n824,seen')
w(' '.join('%d:%d,%d,%d'%(v,e[0],e[1],seenv[v]) for v,e in sorted(eff.items())))
w('## D seen without either (vnum:spawn lines)')
w(' '.join('%d:%d'%(v,n) for v,n in sorted(seenv.items()) if v not in eff and n>=15))
o.close()
