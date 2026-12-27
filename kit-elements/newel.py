# usage: newel.py bossdata.json dirs...  Monster skills of another element than the monster's: recorded blows against the
# formula without (old) and with (new) the skill's element. Numbers only, no names or ids.
import sys,os,collections,statistics as S
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bossrec as b
def pts(cards,e,l):
    r=0
    for c in cards:
        if c[0]==7 and c[1]==e-1: r+=int(c[2]/4)*(l if c[2]%4==1 else 1)
    return r
def new(v,sk,sl,tl,d,arm,dup,te,res,dist,npc):
    m=b.D['m'][v]; s=b.D['s'].get(sk); l=sl or m[0]
    old=b.predict0(v,sk,sl,tl,d,arm,dup,te,res,dist,npc)
    if not s or s[1] in(0,m[11]): return old
    e=s[1]; mn,mx=m[3],m[4]
    if l!=m[0]: x=b.D['lev']['%d.%d'%(m[1],m[2])]; mn+=x[l][0]-x[m[0]][0]; mx+=x[l][1]-x[m[0]][1]
    add=b.bcadd(s[4],s[0],l); lead=m[17]-dup; o=[]
    for a in(mn,mx):
        if s[0]!=m[2] and s[0] in(0,1,2): a=a*30//100
        a+=add+l-tl
        if lead>0: a+=int(a*b.UB[min(lead,13)])
        o.append(int(max(0,((a+100)*m[12]/100+pts(s[4],e,l))*(100-res[e-1])/100*(1 if npc and te==0 else b.EL[e][min(te,4) if te>0 else 0]))))
    return old[0]+o[0],old[1]+o[1],old[2]
def run(a):
    b.D['use']=set(b.D['m']); b.predict0=b.predict; cap=[]
    P=b.predict
    def both(*k): 
        o=P(*k); n=new(*k); return o+(n[0],n[1],k[3],k[7],tuple(k[8]),tuple(k[4]))
    b.predict=both
    try: fi,H,C=b.work(a)
    finally: b.predict=P
    return [r for r in H if (s:=b.D['s'].get(r[2])) and s[1] not in(0,b.D['m'][r[1]][11])], collections.Counter((c[1],c[2]) for c in C), [(r[1],r[3],r[4]) for r in H if r[2]==0 and r[3]=='P' and r[4]>0]
if __name__=='__main__':
    import multiprocessing as mp
    b.init(sys.argv[1]); L=[];sz=set()
    for a in sys.argv[2:]:
        for r,_,fs in (os.walk(a) if os.path.isdir(a) else [(os.path.dirname(a),0,[os.path.basename(a)])]):
            for f in sorted(fs):
                p=os.path.join(r,f); z=os.path.getsize(p)
                if f.lower().endswith(('.txt','.log','.jsonl','.tsv')) and z and z not in sz: sz.add(z);L.append(p)
    L.sort(key=lambda f:-os.path.getsize(f)); G=collections.defaultdict(list); K=collections.Counter(); seen=set(); BB=collections.defaultdict(list)
    with mp.Pool(max(2,(os.cpu_count() or 4)-1),b.init,(sys.argv[1],)) as p:
        for R,c,bb in p.imap_unordered(run,enumerate(L)):
            K+=c
            for v,_,x in bb: BB[v].append(x)
            for r in R:
                if r[0] in seen: continue
                seen.add(r[0]); G[r[1],r[2]].append(r)
    print('files',len(L))
    for (v,sk),rs in sorted(G.items()):
        m=b.D['m'][v]; own=sum(n for (a,_),n in K.items() if a==v); bs=sorted(BB[v])
        print(f"#{v} s{sk} L{m[0]} el{m[11]}>{b.D['s'][sk][1]} rate{m[12]} casts {K[v,sk]} of {own} | plain blows on the player n{len(bs)} med {bs[len(bs)//2] if bs else '-'} max {bs[-1] if bs else '-'}")
        for T in 'PMNO':
            h=[r for r in rs if r[3]==T and r[4]>0]; z=sum(1 for r in rs if r[3]==T and r[4]<=0)
            if not h: 
                if z: print('  ',T,'only zero',z)
                continue
            d=sorted(r[4] for r in h); print('  ',T,'n',len(d),'zero',z,'dmg',d[0],d[len(d)//2],d[-1])
            Q=collections.defaultdict(list)
            for r in h:
                if r[14]: Q[r[14][5:]+(r[14][:2],r[14][3:5],r[16],r[9])].append(r[4])
            for k,x in sorted(Q.items(),key=lambda q:-len(q[1]))[:8]:
                x.sort(); print(f"      L{k[-1]} on {k[-2]} tl{k[0]} el{k[1]} res{'/'.join(map(str,k[2]))} def{'/'.join(map(str,k[3]))} n{len(x)} obs {x[0]}-{x[len(x)//2]}-{x[-1]} old {k[4][0]:.0f}-{k[4][1]:.0f} new {k[5][0]:.0f}-{k[5][1]:.0f}")
