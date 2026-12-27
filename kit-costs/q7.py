#!/usr/bin/env python3
"""usage: q7.py <game.json> <folder>... -- every landing of a monster's own card right after its blow, with the blow; and my mates' own cards on monsters. Numbers only."""
import sys,re,os,hashlib,json
from collections import Counter,defaultdict
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(?:Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t(?:R)\s*\tW\s*\t)((?:c_info|at|lev|in|out|die|su|bf|pst|c_mode|guri|cond|eff|st) .+)$')
G=json.load(open(sys.argv[1]))
OWN={v:{str(b[2]):b[1] for b in l if b[0]==2511 and b[5]==1} for v,l in G['BM'].items()};OWN={v:x for v,x in OWN.items() if x}
def work(fn):
    me=None;lvl=0;vn={};fb={};mh={};IX=Counter();born={};mates=set();lt=0;R=[];H=Counter();P=Counter();PH=Counter();lh={};lp={};cards={};day=0;morph='?'
    try: fh=open(fn,encoding='latin1')
    except OSError: return None
    for l in fh:
        m=LINE.match(l.rstrip('\r\n '))
        if not m: continue
        try:
            g=m.groups();b=0 if g[0] else 4;t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
            if lt-t-day<-1e9: pass
            f=g[8].split(' ');h=f[0];n=len(f)
            if h=='c_info' and n>6 and f[6].isdigit(): me=f[6]
            elif h=='at' and n>4: me=f[1];vn.clear();mates.clear();lh.clear();lp.clear()
            elif h=='lev' and f[1].isdigit(): lvl=int(f[1])
            elif h=='c_mode' and n>3 and f[2]==me: morph=f[3]
            elif h=='pst' and n>2 and f[1]=='2': mates.add(f[2])
            elif h=='in' and n>4 and f[1] in('2','3'): vn[(f[1],f[3])]=f[2];fb.pop((f[1],f[3]),None);mh.pop((f[1],f[3]),None);born[(f[1],f[3])]=t
            elif h=='su' and n>16:
                k=(f[1],f[2]);q=(f[3],f[4]);v=vn.get(k)
                if q[0]=='3': mh.setdefault(q,[t,0,0,t]);u=mh[q];u[1]+=1;u[2]=int(f[12]);u[3]=t
                if v not in OWN: continue
                if q==('1',me) and k[0]=='3':
                    dmg=int(f[13]);mode=f[14]
                    held=[c for c in OWN[v] if cards.get(c,0)>t]
                    H[(v,mode,'basic' if f[5]=='0' else 'skill',lvl//10*10)]+=1
                    if k not in fb: fb[k]=[t,0,t,t]
                    fb[k][1]+=1;fb[k][2]=fb[k][3];fb[k][3]=t;u=mh.get(k)
                    ix=[fb[k][1],round(t-fb[k][0],1),round(t-fb[k][2],1),u[1] if u else 0,u[2] if u else 100,round(t-u[3],1) if u else -1]
                    IX[(min(ix[0],20))]+=sum(OWN[v].values())/100
                    lh[k]=(t,f[5],mode,dmg,int(f[12]),v,len(held),ix)
                elif k[0]=='2' and k[1] in mates and q[0]=='3' and f[11]=='1':
                    PH[(v,f[14],'basic' if f[5]=='0' else 'skill')]+=1;lp[q]=(t,v,f[14],f[5])
            elif h=='bf' and n>3:
                q=f[3].split('.');k=(f[1],f[2])
                if len(q)!=3: continue
                c=q[1];d=int(q[2])
                if k==('1',me):
                    if d>0 and not cards.get(c,0)>t:
                        z=[x for x in lh.values() if 0<=t-x[0]<.15 and c in OWN[x[5]]]
                        if z:
                            x=max(z);R.append([x[5],c,OWN[x[5]][c],x[1],x[2],x[3],x[4],x[6],lvl]+x[7])
                    cards[c]=t+d/10 if d>0 else 0
                elif k in lp and 0<=t-lp[k][0]<.15 and d>0 and c in OWN[lp[k][1]]: P[(lp[k][1],c,OWN[lp[k][1]][c],lp[k][2],'basic' if lp[k][3]=='0' else 'skill')]+=1
        except(ValueError,IndexError): continue
    return R,H,P,PH,IX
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
    R=[];H=Counter();P=Counter();PH=Counter();IX=Counter()
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for r in pool.imap_unordered(work,u,1):
            if r: R+=r[0];H.update(r[1]);P.update(r[2]);PH.update(r[3]);IX.update(r[4])
    print('landings: monster card chance skill hitmode damage hp% held level | its n-th blow on me, seconds since its first, since its last, blows it took, its hp%, seconds since it was last struck')
    print(' ; '.join(' '.join(map(str,x)) for x in sorted(R,key=lambda x:(int(x[0]),x[1]))))
    print('expected landings at the data chance by n-th blow (20 = 20 and more):',' '.join('%d:%.0f'%k for k in sorted(IX.items())))
if __name__=='__main__': main()
