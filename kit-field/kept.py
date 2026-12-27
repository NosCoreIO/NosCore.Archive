# kept.py bossdata.json files/dirs: how often monsters cast a single-target skill that outreaches their blow, by distance and cast chance. Numbers only.
import sys,os,json,collections,re
D=json.load(open(sys.argv[1])); M={int(k):v for k,v in D['m'].items()}; S={int(k):v for k,v in D['s'].items()}
def cand(v):
    m=M[v]; sl=m[24]; o={}
    for i in range(0,len(sl)-2,3):
        s=S.get(sl[i])
        if sl[i]>0 and s and sl[i+2]!=2 and s[3][0]==0 and s[3][1]==0 and s[2][5]>0 and s[3][2]>max(1,m[21]): o[sl[i]]=sl[i+1]
    return o
C={v:cand(v) for v in M}; C={v:c for v,c in C.items() if c}
R=collections.defaultdict(lambda:[0,0,0,0,0])   # near casts, far casts, near blows with the skill ready, far blows ready, never known
KEEP=re.compile(r'(c_map|at|in [123]|mv 3|mv [12]|walk|tp|out|die|su 3|c_info|cond 1) ')
def lines(p):
    for l in open(p,encoding='latin-1'):
        l=l.rstrip('\r\n'); m=re.search(r'(\d\d):(\d\d):(\d\d)(?:[.,](\d+))?',l[:60]); t=int(m[1])*3600+int(m[2])*60+int(m[3])+float('0.'+(m[4] or '0')) if m else None
        if l[:1]=='{':
            try:l=json.loads(l).get('Raw') or ''
            except Exception: continue
        else:
            l=l.split('\t')[-1] if '\t' in l else re.sub(r'^(?:\[[^\]]*\]\s*)*','',l)
            l=re.sub(r'^\d+[ \t]+(?=[a-z_]+\d? )','',l)
        if KEEP.match(l): yield t,l.strip()
files=[]
for a in sys.argv[2:]:
    if os.path.isdir(a):
        for r,_,fs in os.walk(a): files+=[os.path.join(r,f) for f in fs if f.lower().endswith(('.txt','.log','.jsonl','.tsv'))]
    else: files.append(a)
sz=set(); done=set()
for p in sorted(files):
    z=os.path.getsize(p)
    if not z or z in sz: continue
    sz.add(z); kind={};pos={};me=None;last={}
    for t,l in lines(p):
        f=l.split(' ');h=f[0]
        try:
            if h=='c_map': kind={};pos={};last={}
            elif h=='at': me=f[1];pos['1',me]=(int(f[3]),int(f[4]))
            elif h=='walk' and me: pos['1',me]=(int(f[1]),int(f[2]))
            elif h=='in':
                if f[1]=='1': pos['1',f[4]]=(int(f[5]),int(f[6]))
                else: kind[f[1],f[3]]=int(f[2]);pos[f[1],f[3]]=(int(f[4]),int(f[5]))
            elif h in('mv','tp'): pos[f[1],f[2]]=(int(f[3]),int(f[4]))
            elif h=='su':
                k=('3',f[2]);v=kind.get(k)
                if v not in C or (l,t) in done: continue
                done.add((l,t)); a,b=pos.get(k),pos.get((f[3],f[4])); sk=int(f[5])
                if not a or not b: continue
                dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1]); d=max(dx,dy)+int(.414*min(dx,dy)); near=d<=max(1,M[v][21])
                if d>25: continue
                for s,rate in C[v].items():
                    q=last.get((k,s)); r=R[v,s,rate]
                    if sk==s: r[0 if near else 1]+=1; last[k,s]=t if t is not None else -1
                    elif sk==0:
                        if t is None: r[4 if near else 3]+=1
                        elif q is None or t-q>S[s][2][5]*.2: r[2 if near else 3]+=1
        except (IndexError,ValueError): continue
print('monster/skill rate% blow-reach skill-reach cooldown | casts near, far | blows near while ready, far, (untimed near)')
for (v,s,rate),r in sorted(R.items(),key=lambda x:x[0][2]):
    if sum(r)>=5: print(f'{v}/{s} {rate}% {M[v][21]} {S[s][3][2]} {S[s][2][5]*.2:.1f}s | {r[0]} {r[1]} | {r[2]} {r[3]} ({r[4]})')
