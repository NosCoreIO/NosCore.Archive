# usage: pair.py bossdata.json dirs...  For each target hit by a monster kind both with a skill of another element and with plain
# blows (or skills of its own element) on one map visit: the two sets of damage side by side. Numbers only, no names or ids.
import sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bossrec as b
SKIP={2112,2113,2114,2637,2638,1492}
def run(a):
    D=b.D; D['use']=set(D['m'])-SKIP; fi,path=a; id2={}; lv={}; G=collections.defaultdict(lambda:collections.defaultdict(list)); visit=0; me=None; mates=set(); res=None; plev=0; pr={}; bf=collections.defaultdict(set); fairy=0
    for t,l in b.lines(path):
        f=l.split(' '); h=f[0]
        try:
            if h=='c_map': id2={};visit+=1
            elif h=='at': me=f[1]
            elif h=='lev': plev=b.num(f[1])
            elif h=='sc': x=[b.num(z) for z in f[1:25]]; pr['me']=(x[14:24])
            elif h=='pairy' and f[1]=='1' and f[2]==me: fairy=b.num(f[4])
            elif h=='sc_p': pr[f[3]]=[b.num(x) for x in f[14:25]]+['L',f[4]]
            elif h=='sc_n': pr[f[3]]=[b.num(x) for x in f[20:31]]+['L',f[4]]
            elif h=='st': lv[f[1],f[2]]=b.num(f[3])
            elif h=='bf':
                c=f[3].split('.'); (bf[f[2]].discard if len(c)>2 and c[2]=='0' else bf[f[2]].add)(b.num(c[1]))
            elif h=='in' and f[1] in '23': id2[f[1],f[3]]=b.num(f[2]); lv.pop((f[1],f[3]),None)
            elif h=='su' and f[1]=='3' and len(f)>14:
                v=id2.get(('3',f[2]))
                if v not in D['use'] or f[3]=='3': continue
                sk=b.num(f[5]); s=D['s'].get(sk); m=D['m'][v]; dm=b.num(f[13])
                if dm<=0 or f[14]=='3': continue
                own=not s or s[1] in(0,m[11])
                if own and s and s[0]!=m[2]: continue
                kind='P' if f[4]==me and f[3]=='1' else 'O' if f[3]=='1' else 'M' if f[4] in pr else 'N'
                G[visit,v,f[3],f[4],kind]['own' if own else sk].append((dm,lv.get(('3',f[2]),0),lv.get((f[3],f[4]),0),id2.get((f[3],f[4])),tuple(pr.get('me' if kind=='P' else f[4],())) ,plev if kind=='P' else 0,fairy if kind=='P' else -1,b.num(f[16]) if len(f)>16 else 0))
        except (IndexError,ValueError): continue
    out=[]
    for (vi,v,_,_,k),q in G.items():
        for sk,x in q.items():
            if sk!='own' and len(q.get('own',()))>=2: out.append((v,sk,k,x[0][1:],[y[0] for y in x],[y[0] for y in q['own']],len({y[4] for y in x+q['own']})))
    return out
if __name__=='__main__':
    import multiprocessing as mp
    b.init(sys.argv[1]); L=[];sz=set()
    for a in sys.argv[2:]:
        for r,_,fs in (os.walk(a) if os.path.isdir(a) else [(os.path.dirname(a),0,[os.path.basename(a)])]):
            for f in sorted(fs):
                p=os.path.join(r,f); z=os.path.getsize(p)
                if f.lower().endswith(('.txt','.log','.jsonl','.tsv')) and z and z not in sz: sz.add(z);L.append(p)
    A=[]; seen=set()
    with mp.Pool(max(2,(os.cpu_count() or 4)-1),b.init,(sys.argv[1],)) as p:
        for R in p.imap_unordered(run,enumerate(L)):
            for r in R:
                k=(r[0],r[1],tuple(r[4]),tuple(r[5][:20]))
                if k not in seen: seen.add(k); A.append(r)
    by=collections.defaultdict(list)
    for r in A: by[r[0],r[1]].append(r)
    for k,rs in sorted(by.items()):
        m=b.D['m'][k[0]]; print(f"#{k[0]} s{k[1]} L{m[0]} el{m[11]}>{b.D['s'][k[1]][1]} rate{m[12]} atk{m[3]}-{m[4]} targets {len(rs)}")
        for r in sorted(rs,key=lambda r:(r[2]=='O',-min(len(r[4]),len(r[5]),8)))[:14]:
            s=sorted(r[4]); o=sorted(r[5]); i=r[3]
            print(f"   {r[2]} kind{i[2]} mobL{i[0]} tl{i[1] or i[4]} hpmax{i[6]} el{i[5]} stats{'/'.join(map(str,i[3]))} sets{r[6]} skill n{len(s)} {s[0]}-{s[len(s)//2]}-{s[-1]} own n{len(o)} {o[0]}-{o[len(o)//2]}-{o[-1]}")
