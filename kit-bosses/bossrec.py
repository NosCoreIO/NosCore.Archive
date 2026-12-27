# usage: bossrec.py bossdata.json files/dirs...   Per boss kind and skill: blows against the formula, share, pace, reach, cards. Numbers only, no names or ids.
import sys,re,os,json,zlib,collections,statistics as S,math
sys.stdout.reconfigure(encoding='utf-8')
KEEP=re.compile(rb'(?:^|[\s"\]])(?:c_info|cond 1|lev|sc|sc_p|sc_n|pairy|in [123]|mv|st [23]|at|tp|c_map|c_mode|bf|bf_e|su|ct|rbr|die|walk) ')
TM=re.compile(r'(\d\d):(\d\d):(\d\d)(?:[.,](\d+))?')
UB=[0.0,0.1,0.15,0.22,0.32,0.43,0.54,0.65,0.9,1.2,2.0,2.2,2.45,3.0]
EL=[[1]*5,[1.3,1,2,1,1.5],[1.3,2,1,1.5,1],[1.3,1.5,1,1,3],[1.3,1,1.5,3,1]]
D=None
def init(p):
    global D
    D=json.load(open(p)); D['m']={int(k):v for k,v in D['m'].items()}; D['s']={int(k):v for k,v in D['s'].items()}; D['use']=set(D['use']); D['top']=set(D['top'])
def lines(path):
    with open(path,'rb') as f:
        for raw in f:
            if not KEEP.search(raw): continue
            s=raw.decode('latin-1').rstrip('\r\n'); m=TM.search(s[:80]) if s[:1]!='{' else TM.search(s)
            t=(int(m[1])*3600+int(m[2])*60+int(m[3])+float('0.'+(m[4] or '0'))) if m else None
            if s[:1]=='{':
                try: j=json.loads(s)
                except Exception: continue
                if str(j.get('Direction') or '').startswith('Send') and not (j.get('Raw') or '').startswith('walk '): continue
                yield t,(j.get('Raw') or '').strip(); continue
            m=re.match(r'\S+\s*\t([RS])\s*\t\S+\s*\t(.*)$',s)
            if m:
                if m[1]=='R' or m[2].startswith('walk '): yield t,m[2].strip()
                continue
            if ('[Client]' in s or '[Send]' in s or '[SEND]' in s) and '] walk ' not in s: continue
            p=re.sub(r'^(?:\[[^\]]*\]\s*)*','',s)
            if re.match(r'^\d+[ \t]',p): p=re.sub(r'^\d+[ \t]+(?=[a-z_]+\d? )','',p)
            yield t,p.strip()
def num(x):
    try: return int(x)
    except Exception: return -9999
def flat(l): return 0 if l<45 else l if l<55 else 2*l if l<60 else 3*l if l<65 else 4*l if l<70 else 5*l
def bcadd(cards,kind,lvl):
    r=0
    for c in cards:
        if c[0]==3 and c[1] in(0,1+kind): n=c[2]; r+=int(n/4)*(lvl if n%4==1 else 1)
    return r
def dfc(v,l,c):
    m=D['m'][v]; b=m[6+c]; a=m[9+c]
    if l and l!=m[0]: x=D['df'][str(m[1])]; b+=x[l][c]-x[m[0]][c]
    return b,a
def predict(v,sk,sl,tl,d,arm,dup,te,res,dist,npc,pct=None):
    """lowest and highest plain blow, by the server's formula; res = resistances to fire, water, light, dark"""
    m=D['m'][v]; l=sl or m[0]; own=m[2]; mn,mx=m[3],m[4]
    if l!=m[0]: x=D['lev']['%d.%d'%(m[1],own)]; mn+=x[l][0]-x[m[0]][0]; mx+=x[l][1]-x[m[0]][1]
    s=D['s'].get(sk) if sk else None; kind=s[0] if s else own
    if kind not in(0,1,2): kind=own
    se=s[1] if s else m[11]; add=bcadd(s[4],kind,l) if s else 0
    e=m[11] if (not s or se in(0,m[11])) else 0
    lead=m[17]-dup; D0=d[kind]
    if lead<0: D0+=int(arm[kind]*UB[min(-lead,13)])
    o=[]
    for a in(mn,mx):
        if s and kind!=own: a=a*(pct or 30)//100
        a+=add+l-tl
        if lead>0: a+=int(a*UB[min(lead,13)])
        p=a-D0
        if kind==1 and 0<=dist<=1: p=p*.7
        ee=int(max(0,(a+100)*m[12]/100*(100-res[e-1])/100*(1 if npc and te==0 else EL[e][min(te,4) if te>0 else 0]))) if e else 0
        o.append((p,ee))
    lo=(o[0][0] if o[0][0]>=5 else 1)+o[0][1]+flat(l); hi=max(5,o[1][0])+o[1][1]+flat(l)
    return lo,hi,kind
def work(a):
    fi,path=a; H=[];C=[];B=[]
    KL={};kind={};lvl={};me=None;lev=-1;sc=None;fairy=0;mates={};npc={};bufs={};pos={};ts=-1;mp=-1;last={};ctt={};pend=[];seen=set()
    try:
        for t,l in lines(path):
            f=l.split(' ');h=f[0]
            try:
                if h=='c_info':
                    i=next((i for i in range(5,len(f)-9) if f[i].isdigit() and len(f[i])>=4),None)
                    if i: me=f[i]
                elif h=='cond' and me is None: me=f[2]
                elif h=='lev': lev=num(f[1])
                elif h=='sc': sc=[num(x) for x in f[1:25]]
                elif h=='pairy' and f[1]=='1' and f[2]==me: fairy=num(f[4])
                elif h=='sc_p': mates[f[3]]=(num(f[2]),num(f[4]),[num(x) for x in f[14:25]])
                elif h=='sc_n': mates[f[3]]=(num(f[2]),num(f[4]),[num(x) for x in f[20:31]])
                elif h=='st':
                    lvl[f[1],f[2]]=num(f[3])
                    if f[1]=='3': KL[mp,kind.get(('3',f[2]))]=num(f[3])
                elif h=='rbr': ts=num(f[1].split('.')[0])
                elif h=='in':
                    if f[1] in'23' and len(f)>5:
                        k=(f[1],f[3]); kind[k]=num(f[2]); pos[k]=(num(f[4]),num(f[5])); bufs.pop(k,None); last.pop(k,None); lvl.pop(k,None)
                    elif f[1]=='1' and len(f)>6: pos['1',f[4]]=(num(f[5]),num(f[6]))
                elif h=='walk':
                    if me: pos['1',me]=(num(f[1]),num(f[2]))
                elif h in('mv','tp'): pos[f[1],f[2]]=(num(f[3]),num(f[4]))
                elif h=='at':
                    me=f[1]; pos['1',me]=(num(f[3]),num(f[4])); mp=num(f[2])
                elif h=='c_map':
                    mp=num(f[2]); kind={};lvl={};pos={};last={}; bufs={k:v for k,v in bufs.items() if k[0]!='3'}
                elif h=='ct' and f[1]=='3': ctt[f[2]]=(t,num(f[6]) if len(f)>6 else 0)
                elif h in('bf','bf_e'):
                    k=(f[1],f[2]);a=f[3].split('.');b=bufs.setdefault(k,set()); cid=num(a[1])
                    if len(a)>2 and a[2]=='0': b.discard(cid)
                    else:
                        b.add(cid)
                        if h=='bf' and t is not None:
                            for q in reversed(pend):
                                if t-q[0]>.35 or t<q[0]: break
                                if q[1]==k: q[2].append(cid); break
                            else: pass
                elif h=='su' and f[1]=='3':
                    k=('3',f[2]); v=kind.get(k)
                    if v is None or v not in D['use'] or len(f)<15: continue
                    key=zlib.crc32(l.encode('latin-1'))
                    sk=num(f[5]);tk=(f[3],f[4]);p1,p2=pos.get(k),pos.get(tk)
                    dist=max(abs(p1[0]-p2[0]),abs(p1[1]-p2[1])) if p1 and p2 else -1
                    q=last.get(k)
                    if q and q[0]==sk and t is not None and q[1] is not None and 0<=t-q[1]<.12: q[2][5]+=1; q[2][6]=max(q[2][6],dist); fresh=False
                    else:
                        gap=round(t-q[1],2) if q and t is not None and q[1] is not None and 0<t-q[1]<90 else None
                        w=ctt.pop(f[2],None); w=round(t-w[0],2) if w and t is not None and w[0] is not None and 0<=t-w[0]<8 else None
                        c=[key,v,sk,num(f[6]),gap,1,dist,dist,w,q[0] if q else None,1 if tk==k else 0,fi,f[2],t,mp]; C.append(c); last[k]=(sk,t,c)
                    dm=num(f[13]);mode=num(f[14]);got=[]
                    pend.append((t if t is not None else -1,tk,got)); pend=pend[-40:]
                    if tk==k: continue
                    tl=te=None; T='?'
                    if f[3]=='1' and tk[1]==me and sc and len(me)>=5: d=sc[14:24];T='P';tl=lev;te=fairy;D3=(d[1],d[3],d[5]);dup=d[0];arm=D3;res=d[6:10];vv=0
                    elif f[3]=='1': T='O'
                    elif f[4] in mates: vv,tl,d=mates[f[4]];T='M';te=d[6];D3=(d[1],d[3],d[5]);dup=d[0];arm=D3;res=d[7:11]
                    elif tk in kind and kind[tk] in D['m']:
                        vv=kind[tk]; T='N'; n=D['m'][vv]; tl=lvl.get(tk) or 0; te=n[11]; x=[dfc(vv,tl,c) for c in(0,1,2)]; D3=[y[0] for y in x]; arm=[y[1] for y in x]; dup=n[18]; res=n[13:17]
                        known=bool(tl); tl=tl or n[0]
                    row=[key,v,sk,T,dm,mode,num(f[16]) if len(f)>16 else 0,num(f[17]) if len(f)>17 else 0,dist,lvl.get(k,-1),mp,len(bufs.get(tk,())),sorted(bufs.get(k,())),got,None,None,0]
                    if T in'PMN' and tl and tl>0: row[14]=(tl,D3,arm,dup,te,res); row[16]=vv
                    H.append(row)
            except (IndexError,ValueError,TypeError): continue
    except OSError: pass
    for r in H:
        if r[9]<=0: r[9]=KL.get((r[10],r[1]),0) or 0
        if r[14]:
            tl,D3,arm,dup,te,res=r[14]
            try: r[14]=predict(r[1],r[2],r[9],tl,D3,arm,dup,te,res,r[8],r[3]=='N')
            except Exception: r[14]=None
    return fi,H,C
def med(x): return round(S.median(x),2) if x else None
def main():
    import multiprocessing as mp
    init(sys.argv[1]); files=[]
    for a in sys.argv[2:]:
        if os.path.isdir(a):
            for r,_,fs in os.walk(a): files+=[os.path.join(r,f) for f in fs if f.lower().endswith(('.txt','.log','.jsonl','.tsv'))]
        else: files.append(a)
    sz=set();L=[]
    for f in sorted(files):
        z=os.path.getsize(f)
        if z and z not in sz: sz.add(z);L.append(f)
    L.sort(key=lambda f:-os.path.getsize(f)); H=[];C=[];own={}
    with mp.Pool(max(2,(os.cpu_count() or 4)-1),init,(sys.argv[1],)) as p:
        for fi,h,c in p.imap_unordered(work,enumerate(L)):
            H+=[r for r in h if own.setdefault(r[0],fi)==fi]; C+=[r for r in c if own.setdefault(('c',r[0]),fi)==fi]
    print('files',len(L),'blows',len(H),'casts',len(C))
    G=collections.defaultdict(list);K=collections.defaultdict(list)
    for r in H: G[r[1]].append(r)
    for r in C: K[r[1]].append(r)
    only=os.environ.get('KINDS'); only=set(map(int,only.split(','))) if only else None
    j=lambda x: '/'.join(map(str,x))
    q3=lambda x: j((x[0],x[len(x)//2],x[len(x)*9//10],x[-1])) if x else '-'
    for v in sorted(K):
        m=D['m'][v]
        if (only and v not in only) or (not only and v not in D['top']): continue
        cs=K[v]; n=len(cs); out=[]
        if n<5: continue
        sl={m[24][i]:m[24][i+1] for i in range(0,len(m[24])-2,3) if m[24][i]>0}
        for sk,k in sorted(collections.Counter(c[2] for c in cs).items()):
            a=[c for c in cs if c[2]==sk]; s=D['s'].get(sk); by=collections.defaultdict(list)
            for c in a:
                if c[13] is not None: by[c[11],c[12],c[14]].append(c[13])
            rec=sorted(round(q-p,1) for x in by.values() for p,q in zip(x,x[1:]) if 0<q-p<120)
            di=sorted(c[7] for c in a if 0<=c[7]<40 and not c[10]); fa=sorted(c[6] for c in a if 0<=c[6]<40 and not c[10]); w=[c[8] for c in a if c[8] is not None]
            t=f" s{sk} {k}x {100*k//n}%/{sl.get(sk,'-')} "
            t+=f"cd{s[2][5]*.2:.1f} cast{s[2][4]*.1:.1f} rng{s[3][2]} rad{s[3][3]} kind{s[0]}" if s else f"cd{m[22]*.2:.1f} rng{m[21]}"
            t+=f" | again {j((rec[0],rec[len(rec)//10],rec[len(rec)//2])) if rec else '-'} wind {med(w)} dist {q3(di)} far {q3(fa)} hits{max(c[5] for c in a)} self{sum(c[10] for c in a)}"
            out.append(t)
            for T in'PMN':
                hs=[r for r in G[v] if r[2]==sk and r[3]==T]
                if not hs: continue
                z=sum(1 for r in hs if r[4]<=0); cr=sum(1 for r in hs if r[5]==3); pl=[r for r in hs if r[4]>0 and r[5]!=3]
                t=f"  {T}{len(hs)} zero{z} crit{cr}"
                if pl:
                    q=sorted(r[4] for r in pl); t+=f" dmg {j((q[0],q[len(q)//2],q[-1]))}"
                    pc=[r[4]/(r[7]//100) for r in pl if r[7]>=100]
                    if len(pc)>2 and len(set(round(x,2) for x in pc))==1: t+=f" ALWAYS {pc[0]:.2f}% of max HP"
                    for nm,g in(('clean',[r for r in pl if r[14] and not r[11] and not r[12]]),('all',[r for r in pl if r[14]])):
                        if not g: continue
                        ins=sum(r[14][0]*.98-2<=r[4]<=r[14][1]*1.02+2 for r in g); rt=sorted(r[4]/max(1,(r[14][0]+r[14][1])/2) for r in g)
                        t+=f" | {nm}{len(g)} in{100*ins//len(g)}% r{rt[0]:.2f}/{med(rt)}/{rt[-1]:.2f} exp{int(S.median(r[14][0] for r in g))}-{int(S.median(r[14][1] for r in g))}"
                got=collections.Counter(c for r in hs if r[4]>0 for c in r[13])
                if got: t+=' cards '+' '.join(f'{c}:{x}' for c,x in got.most_common(5))+f' of {len(hs)-z}'
                out.append(t)
            if s and any(b[0]==25 for b in s[4]): out.append('  data cards '+' '.join(f'{b[3]//4}@{b[2]//4}%' for b in s[4] if b[0]==25))
        gaps=sorted(c[4] for c in cs if c[4]); lv=collections.Counter(r[9] for r in G[v])
        print(f"#{v} L{m[0]} cls{m[2]} el{m[11]}/{m[12]} up{m[17]} atk{m[3]}-{m[4]} lv{dict(lv.most_common(4))} maps{[x for x,_ in collections.Counter(c[14] for c in cs).most_common(4)]} files{len({c[11] for c in cs})} gap {j((gaps[len(gaps)//10],med(gaps))) if gaps else '-'}")
        print('\n'.join(out))
if __name__=='__main__': main()
