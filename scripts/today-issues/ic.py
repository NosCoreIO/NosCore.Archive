# ic.py files...  one block per visit to map 2004 (Instant Combat). Counts only, no names.
import sys,re,json,os,collections,hashlib
T=re.compile(r'(\d\d):(\d\d):(\d\d)(?:[.,](\d+))?')
def lines(path):
    with open(path,'rb') as f:
        for raw in f:
            s=raw.decode('latin-1').rstrip('\r\n'); ts=None; snd=False
            if s.startswith('{'):
                try: j=json.loads(s)
                except Exception: continue
                p=(j.get('Raw') or '').rstrip('\r\n'); snd=str(j.get('Direction') or '').startswith('Send')
                for k,v in j.items():
                    if isinstance(v,str) and k!='Raw':
                        m=T.search(v)
                        if m: ts=m
            else:
                m=re.match(r'^(?:\[[^\]]*\]\s*)*',s); pre=s[:m.end()]; p=s[m.end():]; snd='[Client]' in pre or '[Send]' in pre
                ts=T.search(pre)
                m2=re.match(r'^([\d:.]+)\t([RS])\t\w*\t',p)
                if m2: ts=T.search(m2[1]) or ts; snd=m2[2]=='S'; p=p[m2.end():]
                p=p.lstrip('\t ')
            p=re.sub(r'^\d+[ \t]+(?=[a-z_#]+)','',p)
            t=None
            if ts: t=int(ts[1])*3600+int(ts[2])*60+int(ts[3])
            yield t,snd,p
seen=set(); boxes=collections.Counter()
def num(x):
    try:return int(x)
    except:return -1
def run(fi,path):
    cur=None; me=None; lev=0; hero=0; mapv=0; out=[]
    for t,snd,p in lines(path):
        a=p.split(' '); h=a[0]
        if snd: continue
        try:
            if h=='c_info':
                i=next((i for i in range(5,len(a)-9) if a[i].isdigit() and len(a[i])>=4),None)
                if i: me=a[i]
            elif h=='lev': lev=num(a[1]); hero=num(a[10]) if len(a)>10 else 0
            if re.search(r'(?<!\d)572[23](?!\d)',p) and h in('sayi','sayi2','ivn','pdti','say','sayitemt','msgi','rdi','parcel','n_inv','inv') : boxes[h,mapv,'5722' if '5722' in p else '5723']+=1
            if h=='c_map':
                mapv=num(a[2])
                if mapv==2004 and a[3]=='1':
                    cur=dict(f=fi,t=t,lv=lev,he=hero,pl=set(),mon=0,ev=[],dmg=0,kills=0,r=[],end=None); out.append(cur)
                elif cur is not None and mapv!=2004: cur['end']=t; cur['endev']=len(cur['ev']); cur['tail']=12; last=cur; cur=None; out[-1]['after']=[]; continue
            if cur is None:
                if out and out[-1].get('tail',0)>0 and h in('msgi','msgi2','sayi','sayi2','evnt','qnamli','infoi'):
                    out[-1]['tail']-=1; out[-1]['after'].append((None if t is None or out[-1]['t'] is None else t-out[-1]['t'],' '.join(a[:12]) if h!='sayi' and h!='sayi2' else ' '.join([h]+a[3:12])))
                continue
            dt=None if t is None or cur['t'] is None else (t-cur['t'])%86400
            if h=='in' and a[1]=='1':
                i=next((i for i in range(3,8) if a[i].isdigit() and len(a[i])>=4),None)
                if i: cur['pl'].add(a[i])
            elif h=='in' and a[1]=='3': cur['mon']+=1
            elif h=='su' and a[1]=='1' and a[2]==me and a[3]=='3':
                cur['dmg']+=max(0,num(a[13])); cur['kills']+=a[11]=='0'
            elif h in('msgi','msgi2'): cur['ev'].append((dt,' '.join(a[:10])))
            elif h in('sayi','sayi2') and a[2]==me:
                s=' '.join(a[3:12]); cur['ev'].append((dt,'sayi '+s))
            elif h in('evnt','ivn'): 
                cur['ev'].append((dt,h+' '+(' '.join(a[1:6]) if h=='evnt' else '.'.join(a[2].split('.')[1:3]))))
            if h=='sayi' or h=='sayi2':
                pass
            if h in('msgi','msgi2') : cur['r'].append((dt,cur['dmg'],cur['kills'],cur['mon']))
        except (IndexError,ValueError): continue
    return out
files=[]
for a in sys.argv[1:]:
    if os.path.isdir(a):
        for r,_,fs in os.walk(a): files+=[os.path.join(r,f) for f in fs if f.lower().endswith(('.txt','.log','.jsonl'))]
    else: files.append(a)
import multiprocessing as mp
def w(z):
    global boxes; boxes=collections.Counter(); o=run(*z); return z[0],[dict(x,pl=len(x['pl'])) for x in o],boxes
if __name__=='__main__':
    B=collections.Counter(); R=[]
    with mp.Pool(max(2,(os.cpu_count() or 4)-2)) as p:
        for fi,o,b in p.imap_unordered(w,sorted(enumerate(files),key=lambda x:-os.path.getsize(x[1]))): B+=b; R+=o
    R.sort(key=lambda x:(x['f'],x['t'] or 0)); n=0; res=[]
    for x in R:
        k=hashlib.md5(repr((x['t'],x['lv'],x['ev'][:40])).encode()).hexdigest()
        if k in seen: continue
        seen.add(k); res.append(x)
    print('visits',len(res),'boxes seen (header,map,item)',dict(B))
    import datetime
    for x in res:
        c=lambda t:'--' if t is None else '%02d:%02d:%02d'%(t//3600,t//60%60,t%60)
        d=datetime.date.fromtimestamp(os.path.getmtime(files[x['f']])); m=re.search(r'(20\d\d-?\d\d-?\d\d)',os.path.basename(files[x['f']]))
        full=any('5722' in e or '5723' in e for _,e in x['ev']); short=x['end'] is not None and x['t'] is not None and (x['end']-x['t'])%86400<60
        print('\n# file',x['f'],m[1] if m else d,'in',c(x['t']),'out',c(x['end']),'level',x['lv'],x['he'],'others seen',x['pl'],'monsters',x['mon'],'kills',x['kills'],'damage',x['dmg'],'BOX' if full else '')
        # rounds: the prize line 4 <wave>, with the items that follow it within 2 s
        ev=x['ev']; pr=[j for j,(t,e) in enumerate(ev) if re.match(r'sayi \d+ (383|384|2384|\d+) 4 [1-5]( |$)',e)]
        if short or full:
            for t,e in ev: print('   ',t,e)
            for t,e in x.get('after',[]): print('    after',t,e)
        else:
            print('   items:',' ; '.join('%s %s'%(t,e) for t,e in ev if e.startswith('ivn')))
        print('   damage at each banner:',' '.join('%s:%d/%d'%(t,d,k) for t,d,k,_ in x['r']))
