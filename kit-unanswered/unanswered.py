# usage: targets.py files/dirs...  Who a monster strikes next. Prints counts only, no names or ids.
import sys,re,os,json,collections
from multiprocessing import Pool
KEEP=re.compile(rb'(?:^|[\s"\]])(?:c_info|rsfp|raidmbf|rdlst|raid|in [123]|mv|at|tp|out|die|su|walk|c_map|revive) ')
TM=re.compile(r'(\d\d):(\d\d):(\d\d)(?:[.,](\d+))?')
def lines(path):
    with open(path,'rb') as f:
        for raw in f:
            if not KEEP.search(raw): continue
            s=raw.decode('latin-1').rstrip('\r\n'); m=TM.search(s[:80]) if s[:1]!='{' else TM.search(s)
            t=(int(m[1])*3600+int(m[2])*60+int(m[3])+float('0.'+(m[4] or '0'))) if m else None
            if t is None: continue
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
def ch(a,b): return max(abs(a[0]-b[0]),abs(a[1]-b[1]))
def work(f):
    # Episodes: a monster has a holder (whom it struck last) and has struck nobody for a while; somebody else strikes it.
    C=collections.Counter(); me=None;pos={};cur={};oth={};own={};area='?';sig=[]
    def close(a,T,res):
        p=cur.get(a); o=oth.get(a,[])
        if not p or not o: return
        gap=T-p[1]
        if gap<0 or gap>120: return
        n=len(o); far=sum(1 for x in o if x[2]); near=sum(1 for x in o if x[3]); both=sum(1 for x in o if x[2] and x[3])
        g='gap 0-3' if gap<3 else 'gap 3-6' if gap<6 else 'gap 6-10' if gap<10 else 'gap 10-20' if gap<20 else 'gap 20+'
        nn='1' if n==1 else '2-3' if n<4 else '4-7' if n<8 else '8+'
        C[(area,'A',g,'others blows',nn,res)]+=1
        if both==n: C[(area,'B holder far(>5) hitter beside(<=2) all along',g,'blows',nn,res)]+=1
    try:
        for T,l in lines(f):
            t=l.split(' ')
            try:
                if t[0]=='walk' and me: pos[me]=(int(t[1]),int(t[2]))
                elif t[0]=='at': me=('1',t[1]);pos={me:(int(t[3]),int(t[4]))};cur={};oth={};own={};area='open' if int(t[2])<2000 else 'other'
                elif t[0]=='rsfp' and t[1]!='0' or t[0]=='rsfp' and t[2] not in('-1','0'): area='timespace'
                elif t[0] in('raidmbf','rdlst') or t[0]=='raid': area='raid'
                elif t[0]=='in' and t[1] in '23': k=(t[1],t[3]);pos[k]=(int(t[4]),int(t[5]));own[k]=t[12]!='-1'
                elif t[0]=='in' and t[1]=='1':
                    i=next(i for i in range(4,9) if t[i].isdigit() and len(t[i])>=4); pos[('1',t[i])]=(int(t[i+1]),int(t[i+2]))
                elif t[0] in('mv','tp'): pos[(t[1],t[2])]=(int(t[3]),int(t[4]))
                elif t[0] in('out','die') and len(t)>2:
                    k=(t[1],t[2]); close(k,T,'gone'); cur.pop(k,None); pos.pop(k,None)
                elif t[0]=='su':
                    a=(t[1],t[2]);b=(t[3],t[4])
                    if len(sig)<40: sig.append(l)
                    if a==b: continue
                    if b[0]=='3' and a[0] in '12' and b in cur and cur[b][0]!=a and b in pos and a in pos and cur[b][0] in pos:
                        oth.setdefault(b,[]).append((T,a,ch(pos[b],pos[cur[b][0]])>5,ch(pos[b],pos[a])<=2))
                    if a[0]=='3' and b[0] in '12' and t[5]=='0':
                        p=cur.get(a)
                        if p: close(a,T,'keep' if p[0]==b else 'turned')
                        cur[a]=(b,T);oth[a]=[]
                    if t[11]=='0':
                        if b[0]=='3': close(b,T,'died'); cur.pop(b,None); oth.pop(b,None)
                        pos.pop(b,None)
            except (ValueError,IndexError,StopIteration): pass
    except OSError: pass
    return '|'.join(sig),C
if __name__=='__main__':
    fs=[]
    for a in sys.argv[1:]:
        if os.path.isdir(a):
            for r,_,n in os.walk(a): fs+=[os.path.join(r,x) for x in n if x.lower().endswith(('.txt','.log','.jsonl'))]
        else: fs.append(a)
    tot=collections.Counter();seen=set();used=0
    with Pool(4) as p:
        for s,c in p.imap_unordered(work,fs):
            if not c or s in seen: continue
            seen.add(s);used+=1;tot+=c
    print('files',len(fs),'used',used)
    for k in sorted({k[:-1] for k in tot},key=str):
        print(*k,' '.join('%s %d'%(r,tot[k+(r,)]) for r in ('turned','keep','died','gone')))
