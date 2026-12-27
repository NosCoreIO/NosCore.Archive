# selfcast2.py dirs (skills with a Range wider than their area; copies of a recording count once): monsters' own skills (aimed at the caster) - how far the chased player and the nearest player stood when each was cast,
# and how far from the caster whoever was struck stood. Numbers only.
import sys,os,re,collections
S={int(s) for s in '388 462 464 465 496 498 499 502 553 554 596 600 601 620 621 622 625 626 667 730 731 732 1002 1040 1041 1042 1043 1201 1224 1229 1234 1251 1253 1303 1304 1309 1310 1314 1514 1685 1689 1690 1694 1697 1712 1767 1778 1838 1842 1847 1851 1896 1915'.split()}
HIT=re.compile(rb'\b(?:su 3 \d+ [123] \d+|ct 3 \d+ [123] \d+ -?\d+ -?\d+) (?:%s) '%b'|'.join(str(s).encode() for s in S))
L=re.compile(rb'(?:^|[\s"\]])((?:su|ct|in|mv|at|tp|walk|c_map|c_info|out|die|rest) [^\r\n"]*)')
D=lambda a,b:max(abs(a[0]-b[0]),abs(a[1]-b[1]))
def read(path):
    ev=[];tot=collections.Counter();data=open(path,'rb').read()
    if not HIT.search(data): return ev,tot
    pos={};me=None;tgt={};v={}
    for x in L.finditer(data):
        f=x[1].decode('latin1').split(' ')
        try:
            h=f[0]
            if h=='c_info': me=('1',f[6])
            elif h=='c_map': pos={k:p for k,p in pos.items() if k==me}
            elif h=='at': me=('1',f[1]);pos={me:(int(f[3]),int(f[4]))}
            elif h=='walk' and me: pos[me]=(int(f[1]),int(f[2]))
            elif h in('mv','tp'): pos[(f[1],f[2])]=(int(f[3]),int(f[4]))
            elif h=='out': pos.pop((f[1],f[2]),None)
            elif h=='in':
                i=(4 if f[1]=='1' else 3); k=(f[1],f[i]); pos[k]=(int(f[i+1]),int(f[i+2]))
                if f[1]!='1': v[k]=int(f[2])
            elif h in('su','ct') and f[1]=='3':
                m=('3',f[2]);t=(f[3],f[4]);s=int(f[5] if h=='su' else f[7]);key=(v.get(m,0),s)
                if s in S and m in pos:
                    P=[p for k,p in pos.items() if k[0]=='1']; at=D(pos[m],pos[t]) if t in pos and t!=m else -1
                    ev.append((h,key,(h,m,t,s,pos[m],pos.get(t),len(pos)),at,min((D(pos[m],p) for p in P),default=-1),D(pos[m],pos[tgt[m]]) if tgt.get(m) in pos else -1))
                if h=='su' and t!=m and s not in S: tgt[m]=t
                tot[v.get(m,0)]+= h=='su'
        except (IndexError,ValueError): continue
    return ev,tot
if __name__=='__main__':
    import multiprocessing as mp
    cast=collections.defaultdict(list);near=collections.defaultdict(list);struck=collections.defaultdict(list);last=collections.defaultdict(list);tot=collections.Counter();seen=set();files=collections.defaultdict(set)
    paths=[os.path.join(r,n) for a in sys.argv[1:] for r,_,fs in os.walk(a) for n in fs if n.lower().endswith(('.txt','.log','.jsonl','.tsv'))]
    with mp.Pool(4) as pool:
        for n,(ev,t) in enumerate(pool.imap(read,paths)):
            tot+=t
            for h,key,sg,at,nr,la in ev:
                if sg in seen: continue
                seen.add(sg)
                if h=='ct': cast[key].append(at);near[key].append(nr);last[key].append(la);files[key].add(n)
                elif at>=0: struck[key].append(at)
    c=lambda l:' '.join(f'{k}:{n}' for k,n in sorted(collections.Counter(l).items()))
    for k in sorted(set(cast)|set(struck),key=lambda k:(k[1],k[0])):
        print('skill',k[1],'by',k[0],'casts',len(cast[k]),'files',len(files[k]),'of',tot[k[0]],'blows of that kind')
        print('   named at',c(cast[k])[:200]);print('   last struck stood at',c(last[k])[:260]);print('   nearest player at',c(near[k])[:260]);print('   struck stood at',c(struck[k])[:260])
