# usage: targets.py files/dirs...  Who a monster strikes next. Prints counts only, no names or ids.
import sys,re,os,json,collections
from multiprocessing import Pool
KEEP=re.compile(rb'(?:^|[\s"\]])(?:c_info|in [123]|mv|at|tp|out|die|su|walk|c_map|revive) ')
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
    C=collections.Counter(); me=None;pos={};cur={};since={};cum={};area='?';sig=[]
    try:
        for T,l in lines(f):
            t=l.split(' ')
            try:
                if t[0]=='walk' and me: pos[me]=(int(t[1]),int(t[2]))
                elif t[0]=='at': me=('1',t[1]);pos={me:(int(t[3]),int(t[4]))};cur={};since={};cum={};area='open' if int(t[2])<2000 else 'inst'
                elif t[0]=='in' and t[1] in '23': pos[(t[1],t[3])]=(int(t[4]),int(t[5]))
                elif t[0]=='in' and t[1]=='1':
                    i=next(i for i in range(4,9) if t[i].isdigit() and len(t[i])>=4); pos[('1',t[i])]=(int(t[i+1]),int(t[i+2]))
                elif t[0] in('mv','tp'): pos[(t[1],t[2])]=(int(t[3]),int(t[4]))
                elif t[0] in('out','die') and len(t)>2: pos.pop((t[1],t[2]),None)
                elif t[0]=='su':
                    a=(t[1],t[2]);b=(t[3],t[4]);d=int(t[13])
                    if len(sig)<40: sig.append(l)
                    if a==b: continue
                    if b[0]=='3' and a[0] in '12': since.setdefault(b,[]).append((a,d,T)); cum.setdefault(b,collections.Counter())[a]+=d
                    # 4, 5 and 6 mark the further targets of an area blow
                    if a[0]=='3' and b[0] in '12' and t[14] in '013' and a in pos:
                        p=cur.get(a)
                        if p and p[0] in pos and p[1]!=T and T-p[1]<20:
                            old=p[0]; oth=[h for h in since.get(a,[]) if h[0]!=old]; s='sw' if b!=old else 'keep'; cu=cum.get(a,{}); n=len(oth)
                            do=ch(pos[a],pos[old]); near=[k for k in pos if k[0] in '12' and k!=old and ch(pos[a],pos[k])<=6]
                            C[(area,'A blows of others',min(n,8),s)]+=1
                            top=max([v for k,v in cu.items() if k!=old],default=0); mine=cu.get(old,0)
                            C[(area,'B damage: '+('nobody hit it' if not cu else 'only the target hit it' if top==0 else 'holder did most' if mine>=top else 'another did more' if top<3*mine else 'another did 3x+'),s)]+=1
                            if n==1: C[(area,'C one blow of another, '+('miss' if oth[0][1]==0 else 'above all the holder did' if oth[0][1]>mine+100 else 'smaller'),s)]+=1
                            if n==0 and near: C[(area,'D no blow, others within 6: %d, holder at %s'%(min(len(near),4),'1-2' if do<=2 else '3-6' if do<=6 else '7-10' if do<=10 else '11+'),s)]+=1
                            if n>0 and near: C[(area,'E blows of others, holder at %s'%('1-2' if do<=2 else '3-6' if do<=6 else '7-10' if do<=10 else '11+'),s)]+=1
                            if s=='sw':
                                hs=[h[0] for h in oth]; k=len(set(hs)); C[(area,'F new target '+('hit it since' if b in hs else 'hit it before' if cu.get(b) else 'never hit it'))]+=1
                                if b in hs and k>1: C[(area,'G of %d hitters: '%min(k,5)+('last' if hs[-1]==b else 'not last'))]+=1; C[(area,'H of %d hitters: '%min(k,5)+('most damage' if max(set(hs),key=lambda x:cu.get(x,0))==b else 'not most'))]+=1
                                if b in pos and near: C[(area,'I new is '+('the nearest other' if ch(pos[a],pos[b])<=min(ch(pos[a],pos[k]) for k in near) else 'not nearest')+(' and nearer than old' if ch(pos[a],pos[b])<do else ''))]+=1
                                C[(area,'J old type %s new type %s'%(old[0],b[0]))]+=1
                        cur[a]=(b,T);since[a]=[]
                    if t[11]=='0':
                        pos.pop(b,None)
                        if b[0]=='3': cum.pop(b,None);cur.pop(b,None)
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
