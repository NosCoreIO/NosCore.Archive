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
    C=collections.Counter(); me=None;pos={};cur={};since={};own={};vn={};area='?';sig=[];lastraid=-1e9
    try:
        for T,l in lines(f):
            t=l.split(' ')
            try:
                if t[0]=='walk' and me: pos[me]=(int(t[1]),int(t[2]))
                elif t[0]=='at': me=('1',t[1]);pos={me:(int(t[3]),int(t[4]))};cur={};since={};own={};vn={};area='open' if int(t[2])<2000 else 'other'
                elif t[0]=='rsfp' and t[1]!='0' or t[0]=='rsfp' and t[2] not in('-1','0'): area='timespace'
                elif t[0] in('raidmbf','rdlst') or t[0]=='raid': area='raid'
                elif t[0]=='in' and t[1] in '23': k=(t[1],t[3]);pos[k]=(int(t[4]),int(t[5]));vn[k]=t[2];own[k]=t[12]!='-1'
                elif t[0]=='in' and t[1]=='1':
                    i=next(i for i in range(4,9) if t[i].isdigit() and len(t[i])>=4); pos[('1',t[i])]=(int(t[i+1]),int(t[i+2]))
                elif t[0] in('mv','tp'): pos[(t[1],t[2])]=(int(t[3]),int(t[4]))
                elif t[0] in('out','die') and len(t)>2: pos.pop((t[1],t[2]),None)
                elif t[0]=='su':
                    a=(t[1],t[2]);b=(t[3],t[4])
                    if len(sig)<40: sig.append(l)
                    if a==b: continue
                    if b[0]=='3' and a[0] in '12': since.setdefault(b,[]).append(a)
                    if a[0]=='3' and b[0] in '12' and t[14] in '013' and a in pos and t[5]=='0':
                        p=cur.get(a)
                        if p and p[0] in pos and p[1]!=T and T-p[1]<20:
                            old=p[0]; oth=[h for h in since.get(a,[]) if h!=old]; s='sw' if b!=old else 'keep'; n=len(oth); d=ch(pos[a],pos[old])
                            kind=lambda k:'player' if k[0]=='1' else 'mate' if own.get(k) else 'ally'
                            dd='at 0-2' if d<=2 else 'at 3-5' if d<=5 else 'at 6-9' if d<=9 else 'at 10+'
                            nn='0' if n==0 else '1' if n==1 else '2-3' if n<4 else '4+'
                            cand=[k for k in pos if k[0] in '12' and k!=old and (k[0]=='1' or k in own) and ch(pos[a],pos[k])<=8]
                            hs=set(oth)
                            if len(hs)==1:
                                h=oth[0]
                                if h in pos:
                                    e=ch(pos[a],pos[h]); ee='0-2' if e<=2 else '3-5' if e<=5 else '6-9' if e<=9 else '10-14' if e<15 else '15+'
                                    near='hitter nearer' if e<d else 'same' if e==d else 'holder nearer'
                                    res='sw' if b==h else 'keep' if b==old else 'x'
                                    C[(area,'P one hitter, holder',kind(old),dd,'hitter',kind(h),'at',ee,res)]+=1
                                    C[(area,'Q one hitter, holder',near,'hitter '+kind(h),res)]+=1
                                    C[(area,'R one hitter, holder',near,'hitter at',ee,res)]+=1
                        cur[a]=(b,T);since[a]=[]
                    if t[11]=='0':
                        pos.pop(b,None)
                        if b[0]=='3': cur.pop(b,None)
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
    for k in sorted({k[:-1] if k[-1] in('sw','keep') else k for k in tot},key=str):
        if k in tot: print(*k,tot[k]); continue
        a,b=tot[k+('sw',)],tot[k+('keep',)]; print(*k,'switch',a,'keep',b,'%.1f%%'%(100*a/(a+b)))
