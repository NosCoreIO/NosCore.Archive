# usage: off.py bossdata.json dirs...  hits by monster skills of another kind or element than the monster's own: numbers only
import sys,os,collections,statistics as S
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bossrec as b
def run(a):
    b.D['use']=set(b.D['m'])
    P=b.predict; cap=[]
    def keep(v,sk,sl,tl,d,arm,dup,te,res,dist,npc,pct=None):
        r=P(v,sk,sl,tl,d,arm,dup,te,res,dist,npc); return r+((tl,tuple(d),tuple(arm),dup,te,tuple(res)),)
    b.predict=keep
    try: fi,H,C=b.work(a)
    finally: b.predict=P
    base=collections.defaultdict(list); out=[]
    for r in H:
        if r[3] not in'PMN' or not r[14]: continue
        v,sk=r[1],r[2]; s=b.D['s'].get(sk); m=b.D['m'][v]; key=(r[3],r[16],r[14][3])
        own=not s or (s[0]==m[2] and s[1] in(0,m[11]))
        if own:
            if r[4]>0 and r[5]!=3: base[key].append(r[4]/((r[14][0]+r[14][1])/2))
        elif r[4]>0: out.append((v,sk,r[9],r[3],r[16],r[14][3],r[4],r[5],r[8],r[11],tuple(r[12]),r[14][0],r[14][1],key,r[0]))
    res=[]
    for o in out:
        q=base.get(o[13]); res.append(o[:13]+((round(S.median(q),2),len(q)) if q else (0,0),o[14]))
    return res
if __name__=='__main__':
    import multiprocessing as mp
    b.init(sys.argv[1]); L=[];sz=set()
    for a in sys.argv[2:]:
        for r,_,fs in os.walk(a):
            for f in sorted(fs):
                p=os.path.join(r,f); z=os.path.getsize(p)
                if f.lower().endswith(('.txt','.log','.jsonl','.tsv')) and z and z not in sz: sz.add(z);L.append(p)
    L.sort(key=lambda f:-os.path.getsize(f)); seen=set(); G=collections.defaultdict(list)
    with mp.Pool(max(2,(os.cpu_count() or 4)-1),b.init,(sys.argv[1],)) as p:
        for R in p.imap_unordered(run,enumerate(L)):
            for r in R:
                if r[-1] in seen: continue
                seen.add(r[-1]); G[r[0],r[1],r[2],r[3],r[4],r[5],r[13]].append(r)
    T=collections.Counter(); 
    for k,r in sorted(G.items(),key=lambda x:(x[0][0],x[0][1],-len(x[1]))):
        q=(k[0],k[1],k[3]); T[q]+=1
        if T[q]>5: continue
        t=k[5]; print(k[0],'s%d'%k[1],'L%d'%k[2],k[3],k[4],'tl%d def%s arm%s up%d el%d res%s'%(t[0],'/'.join(map(str,t[1])),'/'.join(map(str,t[2])),t[3],t[4],'/'.join(map(str,t[5]))),'own-kind blows r%s n%d'%k[6],'n%d'%len(r),'exp%d-%d'%(r[0][11],r[0][12]),'dmg',' '.join(f"{x[6]}{'' if x[7]==0 else 'm%d'%x[7]}{'b%d'%x[9] if x[9] else ''}{'c'+'.'.join(map(str,x[10])) if x[10] else ''}" for x in sorted(r,key=lambda x:x[6])[:14]))
