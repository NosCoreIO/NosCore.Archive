# selfcast.py dirs: monsters' own skills (aimed at the caster) - how far the chased player and the nearest player stood when each was cast,
# and how far from the caster whoever was struck stood. Numbers only.
import sys,os,re,collections
S={int(s) for s in '415 417 426 427 428 445 449 451 452 462 464 465 496 498 499 502 503 504 515 516 517 527 529 566 573 577 602 620 621 622 625 626 667 553 554 586 596 600 601 627 643'.split()}
HIT=re.compile(rb'\b(?:su 3 \d+ [123] \d+|ct 3 \d+ [123] \d+ -?\d+ -?\d+) (?:%s) '%b'|'.join(str(s).encode() for s in S))
L=re.compile(rb'(?:^|[\s"\]])((?:su|ct|in|mv|at|tp|walk|c_map|c_info|out|die|rest) [^\r\n"]*)')
D=lambda a,b:max(abs(a[0]-b[0]),abs(a[1]-b[1]))
cast=collections.defaultdict(list);near=collections.defaultdict(list);struck=collections.defaultdict(list);last=collections.defaultdict(list);tot=collections.Counter();seen=set();files=collections.defaultdict(set)
for a in sys.argv[1:]:
    for r,_,fs in os.walk(a):
        for fn in fs:
            if not fn.lower().endswith(('.txt','.log','.jsonl','.tsv')): continue
            data=open(os.path.join(r,fn),'rb').read()
            if not HIT.search(data): continue
            pos={};me=None;tgt={};v={}
            for x in L.finditer(data):
                f=x[1].decode('latin1').split(' ')
                try:
                    h=f[0]
                    if h=='c_info': me=('1',f[6])
                    elif h=='c_map': pos={k:p for k,p in pos.items() if k==me}
                    elif h=='at': me=('1',f[1]);pos={};pos[me]=(int(f[3]),int(f[4]))
                    elif h=='walk' and me: pos[me]=(int(f[1]),int(f[2]))
                    elif h=='mv': pos[(f[1],f[2])]=(int(f[3]),int(f[4]))
                    elif h=='tp': pos[(f[1],f[2])]=(int(f[3]),int(f[4]))
                    elif h=='out': pos.pop((f[1],f[2]),None)
                    elif h=='in':
                        i=(4 if f[1]=='1' else 3); k=(f[1],f[i]); pos[k]=(int(f[i+1]),int(f[i+2]))
                        if f[1]!='1': v[k]=int(f[2])
                    elif h in('su','ct') and f[1]=='3':
                        m=('3',f[2]);t=(f[3],f[4]);s=int(f[5] if h=='su' else f[7])
                        if s in S and m in pos:
                            key=(v.get(m,0),s); P=[p for k,p in pos.items() if k[0]=='1']
                            sig=(fn[-14:],x.start()) 
                            if h=='ct':
                                cast[key].append(D(pos[m],pos[t]) if t in pos and t!=m else -1); files[key].add(fn)
                                if P: near[key].append(min(D(pos[m],p) for p in P))
                                if tgt.get(m) in pos: last[key].append(D(pos[m],pos[tgt[m]]))
                            elif t!=m and t in pos: struck[key].append(D(pos[m],pos[t]))
                        if h=='su' and t!=m and s not in S: tgt[m]=t
                        tot[v.get(m,0)]+= h=='su'
                except (IndexError,ValueError): continue
c=lambda l:' '.join(f'{k}:{n}' for k,n in sorted(collections.Counter(l).items()))
for k in sorted(set(cast)|set(struck),key=lambda k:(k[1],k[0])):
    print('skill',k[1],'by',k[0],'casts',len(cast[k]),'files',len(files[k]),'of',tot[k[0]],'blows of that kind')
    print('   named at',c(cast[k])[:200]);print('   last struck stood at',c(last[k])[:260]);print('   nearest player at',c(near[k])[:260]);print('   struck stood at',c(struck[k])[:260])
