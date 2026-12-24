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
hits=collections.Counter();land=collections.Counter()
selfa=collections.Counter();atks=collections.Counter();took=collections.Counter();selft=collections.Counter();selfo=collections.Counter()
spd=collections.defaultdict(collections.Counter)
deaths=collections.Counter();dsum=collections.Counter();hitsum=collections.Counter();othersum=collections.Counter();dn=collections.Counter()
ctx=collections.defaultdict(list)
effs=collections.Counter();effgap=collections.defaultdict(list);effhp=collections.Counter()
kills=collections.Counter();dropc=collections.Counter();killgap=collections.Counter()
pres=collections.defaultdict(lambda:[0,0])
seen=set();atkok=collections.Counter();miss=collections.Counter();missland=collections.Counter();stn=collections.defaultdict(lambda:[0,0]);bfc=collections.Counter();STUN={v for v,b in C.items() if b['1ST'][0][1]=='19' and 0<=1};seenv=collections.Counter()
files=sys.argv[5:]
sigs=set()
MOVEV={206,207,226,227,228,2648,295,296,297,298,2663,284,1403}
for f in files:
    try: P=list(rd(f))
    except Exception as e: print('skip',type(e)); continue
    if not P: continue
    vn={};pos={};hp={};mp_='0';lvl=0;me=None;inst=False
    lasthit={};lastatk={};lastdeath=[];lasteff={};recent=[]  # recent player-skill hits
    pend=[] # (t,tt,tid,v,attacker)
    phit=[] # own hits on monsters
    sus=None
    kl=[]
    fired=set();rb=[]
    for i,(t,k) in enumerate(P):
        h=k[0]
        try:
            if h=='at': me=k[1];mp_=k[2];vn={};pos={};hp={};pend=[];phit=[];kl=[];lastdeath=[];inst=int(k[2])>=2000 and int(k[2]) not in range(2500,2800)
            elif h=='lev': lvl=int(k[1])
            elif h=='in' and k[1]=='3':
                v=int(k[2]);i3=k[3];new=i3 not in vn
                vn[i3]=v;pos[i3]=(int(k[4]),int(k[5]));hp[i3]=int(k[7])
                sg=(os.path.basename(f),mp_,i3,int(t)//5)
                seenv[v]+=1
                if new:
                    src=None
                    for td,dv,(x,y) in reversed(lastdeath[-12:]):
                        if t-td<1.5 and v in summ.get(dv,()) and abs(x-int(k[4]))<=6 and abs(y-int(k[5]))<=6: src=('D',dv);break
                    if not src:
                        for ci,cv in list(vn.items()):
                            if ci!=i3 and v in summ.get(cv,()) and ci in pos and abs(pos[ci][0]-int(k[4]))<=6 and abs(pos[ci][1]-int(k[5]))<=6:
                                if t-lasthit.get(ci,-9)<0.6: src=('H',cv);break
                                src=('O',cv)
                    if src: {'D':dsum,'H':hitsum,'O':othersum}[src[0]][(src[1],v)]+=1
            elif h=='mv' and k[1]=='3':
                i3=k[2];pos[i3]=(int(k[3]),int(k[4]))
                if i3 in vn: spd[vn[i3]][int(k[5])]+=1
            elif h=='su' and len(k)>14:
                a,aid,tt,tid,sk=k[1],k[2],k[3],k[4],int(k[5]);al=k[11];dmg=int(k[13]);
                ok=dmg>0
                rb=[q for q in rb if t-q[0]<0.12]
                if a=='3' and aid in vn:
                    v=vn[aid];atks[v]+=1;lastatk[aid]=t
                    if ok or k[14]!='1': atkok[v]+=1
                    for q in list(rb):
                        if q[1]=='3' and q[2]==aid and q[3] in[z[1] for z in onhit.get(v,())if z[2]==2]: selfa[(v,q[3])]+=1;rb.remove(q)
                    if ok and al=='1' and tt in('1','2'):
                        cs=[c for c in onhit.get(v,())if c[2]!=2]
                        if cs:
                            
                            hits[(v,tt)]+=1
                            for q in list(rb):
                                if q[1]==tt and q[2]==tid and q[3] in[z[1] for z in cs]: land[(v,tt,q[3])]+=1;rb.remove(q)
                            if tt=='2' and any(z[1] in STUN for z in cs):
                                stn[(v)][0]+=1; stn[v][1]+=any(q[1]=='c2' and q[2]==tid for q in rb)
                    elif tt in('1','2') and onhit.get(v) and k[14]=='1':
                        miss[v]+=1
                        for q in list(rb):
                            if q[1]==tt and q[2]==tid and q[3] in[z[1] for z in onhit[v]]: missland[v]+=1;rb.remove(q)
                if tt=='3' and tid in vn:
                    v=vn[tid]
                    if ok:
                        lasthit[tid]=t;took[v]+=1
                        for q in list(rb):
                            if q[1]=='3' and q[2]==tid and q[3] in[z[1] for z in onhit.get(v,())if z[2]==2]: selft[(v,q[3])]+=1;rb.remove(q)
                    if al=='0':
                        deaths[v]+=1;lastdeath.append((t,v,pos.get(tid,(0,0))))
                        if a in('1','2') :
                            g=lvl-int(M[v]['LEVEL'][0][1]) if v in M else 99
                            own=(a=='1' and aid==me)
                            if own and -9<g<10 and int(mp_)<2000: kills[v]+=1;kl.append((t,v,pos.get(tid,(0,0)),set()))
                        if v in(154,592,694,715,716,1023) and len(ctx[('death',v)])<4:
                            out=[]
                            for t2,q in P[i:i+250]:
                                if t2-t>2.5: break
                                if tid in q[1:6] or q[0] in('eff_g','guri') : out.append('%.2f '%(t2-t)+' '.join('T' if z==tid else 'A' if z==aid else ('id' if len(z)>5 else z) for z in q[:18]))
                            ctx[('death',v)].append(out)
                    elif a=='1' and aid==me and ok and sk in skc:
                        for p,c,tg in skc[sk]:
                            if cty.get(c)!='2' or tg==2: pass
                            r=sum(x[2] for x in resist.get(v,()) if clv.get(c,99)<=x[1] and x[0]==0)
                            e=pres[(p,r,c)];e[0]+=1
                            if al=='1' and any(q[1]=='3' and q[2]==tid and q[3]==c for q in rb): e[1]+=1
                            if al!='1': e[0]-=1
            elif h=='bf' and len(k)>3:
                b=k[3].split('.')
                if len(b)>=2:
                    c=int(b[1]);dur=b[2] if len(b)>2 else '1'
                    if dur!='0':
                        rb.append((t,k[1],k[2],c));bfc[(k[1],cty.get(c))]+=1
            elif h=='cond' and k[1]=='2' and (k[3]=='1' or k[4]=='1'): rb.append((t,'c2',k[2],0))
            elif h=='c_mode' and k[1]=='3' and k[3]!='-1' and k[2] in vn:
                v=vn[k[2]]
                if len(ctx[('cmode',v)])<4:
                    out=[]
                    for t2,q in P[max(0,i-120):i+160]:
                        if -4<t2-t<6 and (k[2] in q[1:6] or q[0] in('guri','eff_g')): out.append('%.2f '%(t2-t)+' '.join('T' if z==k[2] else('id' if len(z)>5 else z) for z in q[:18]))
                    ctx[('cmode',v)].append(out)
            elif h=='eff' and k[1]=='3' and k[2] in vn:
                e=int(k[3]);v=vn[k[2]];effs[(e,v)]+=1
                key=(k[2],e)
                if key in lasteff and len(effgap[e])<20000: effgap[e].append(t-lasteff[key])
                lasteff[key]=t
            elif h=='drop':
                it=int(k[1]);x,y=int(k[3]),int(k[4])
                for td,v,(px,py),s in reversed(kl):
                    if t-td<1.2 and abs(px-x)<=5 and abs(py-y)<=5: 
                        dropc[(v,it)]+=1;break
        except (ValueError,IndexError): continue
o=open(sys.argv[4],'w')
def w(*a): print(*a,file=o)
w('## bf by target type and buff type',dict(bfc))
w('## misses with a card landed',sum(miss.values()),sum(missland.values()))
w('## stun cards on mates: hits, cond', {v:x for v,x in stn.items() if x[0]>20})
w('## onhit: vnum targettype hits expected[(pct,card,rec)] landed')
for (v,tt),n in sorted(hits.items(),key=lambda x:-x[1]):
    if n>=30: w(v,tt,n,onhit[v],{c:n2 for (v2,t2,c),n2 in land.items() if v2==v and t2==tt})
w('## self cards: vnum attacks hitsTaken expected | after own attack | after being hit | other')
for v in sorted(set(x[0] for x in list(selfa)+list(selft)+list(selfo))|{v for v in atks if any(q[2]==2 for q in onhit.get(v,())) and atks[v]>30}):
    w(v,atks[v],took[v],[q for q in onhit[v] if q[2]==2],{c:n for (x,c),n in selfa.items() if x==v},{c:n for (x,c),n in selft.items() if x==v},{c:n for (x,c),n in selfo.items() if x==v})
w('## speeds: vnum datspeed spawnlines speeds')
for v in sorted(spd):
    s=int(M[v]['PREATT'][0][4]) if v in M else 0
    n=sum(spd[v].values()); odd=sum(c for a,c in spd[v].items() if a not in(s,s*3//2))
    if v in MOVEV or (n>50 and odd>n*0.1): w(v,s,seenv[v],spd[v].most_common(7))
w('## summons: vnum deaths takenhits D H O')
for v in sorted(set(k[0] for k in list(dsum)+list(hitsum)+list(othersum))|{v for v in deaths if summ.get(v)}):
    w(v,deaths[v],took[v],'D',{k[1]:n for k,n in dsum.items() if k[0]==v},'H',{k[1]:n for k,n in hitsum.items() if k[0]==v},'O',{k[1]:n for k,n in othersum.items() if k[0]==v})
w('## eff by id: total, vnums, median gap')
tot=collections.Counter()
for (e,v),n in effs.items(): tot[e]+=n
for e,n in tot.most_common(60):
    g=sorted(effgap[e]); w(e,n,'gap',round(g[len(g)//2],1) if g else None,[(v,c) for (x,v),c in effs.most_common(4000) if x==e][:14])
w('## drops: vnum kills item expected/100000 seen')
for v,n in kills.most_common():
    if n<15: break
    w(v,n,{it:(c,dropc[(v,it)]) for it,c in drops.get(v,{}).items()},'extra',{k[1]:c for k,c in dropc.items() if k[0]==v and k[1] not in drops.get(v,{})})
w('## player skill cards on monsters: pct resist card tries landed')
for (p,r,c),(a,b) in sorted(pres.items()):
    if a>=8: w(p,r,c,'lv',clv.get(c),a,b)
w('## context')
for k,l in ctx.items():
    for x in l:
        w(k); 
        for y in x: w('   ',y)
o.close()
