# kings.py bossdata.json <dirs>: blows of the Castra monsters whose skill changed, and what followed the sixth lever. Numbers only.
import sys,os,collections as C
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bossrec as B
B.init(sys.argv[1]); W={'276','277','245','246','263','264'}
fs=[os.path.join(r,f) for d in sys.argv[2:] for r,_,x in os.walk(d) for f in x if os.path.getsize(os.path.join(r,f))<4e8]
print(len(fs),'files'); T=C.defaultdict(list); n=0
for f in fs:
    v={};lvl={};mp=None;log=[];hpm={}
    try:
        for t,p in B.lines(f):
            a=p.split(' ')
            try:
                if a[0]=='c_map': mp=a[2]
                elif a[0]=='in' and a[1]=='3':
                    v[a[3]]=a[2]
                    if mp=='2501' and a[2]=='276': log.append((t,'king comes',a[4],a[5]))
                elif a[0]=='in' and a[1]=='1': lvl[a[4]]=(a[32] if len(a)>32 else '?')
                elif a[0]=='st': hpm[a[2]]=(a[3],a[7] if len(a)>7 else '')
                elif a[0]=='su' and a[1]=='3' and v.get(a[2]) in W:
                    k=(mp if mp in('2501','2502') else 'other',v[a[2]],a[5],'on '+a[3],'how '+a[14]); T[k].append(int(a[13]))
                    if mp=='2501' and v[a[2]]=='276': log.append((t,'blow',a[5],'on '+a[3],a[13],'how '+a[14],'left '+a[12]+'%','alive '+a[11],'who',hash(a[4])%97))
                elif a[0]=='su' and mp=='2501' and a[3]=='3' and v.get(a[4])=='276' and a[11]=='0': log.append((t,'king dies'))
                elif mp=='2501' and a[0]=='su' and a[1]=='3' and a[3]=='1' and a[11]=='0': log.append((t,'player falls to',v.get(a[2]),a[5],a[13]))
            except (IndexError,ValueError): pass
    except Exception as e: print('skipped one',type(e).__name__); continue
    if log:
        n+=1; print('== run',n,'entries',len(log),'players seen',len(lvl))
        for x in log[:160]: print(round(x[0] or 0,1),*x[1:])
for k,x in sorted(T.items()): x.sort(); print(*k,'n',len(x),'zero',sum(y==0 for y in x),'min',next((y for y in x if y),0),'median',x[len(x)//2],'max',x[-1])
