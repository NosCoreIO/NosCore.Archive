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
