# Chicken King raid: every chick/Gamecock seen, with what blows take from it. Counts only, no names or ids.
import sys,os,re,json,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from capread import lines
V={'383','384','385','386','387','388','416'}
def num(x):
    try:return int(x)
    except:return -1
files=[os.path.join(d,f) for r in sys.argv[1:] for d,_,fs in os.walk(r) for f in fs if f.lower().endswith(('.txt','.log','.json','.jsonl')) and os.path.getsize(os.path.join(d,f))>2000]
seen=set()
for fi,path in enumerate(sorted(files)):
    mons={}; mapv=0; enter=None; pl=set(); ev=[]; members=0; bosshp=100; runs=[]; hit=False
    try: it=list(lines(path))
    except Exception as e: continue
    if not any(' 388 ' in p and p.startswith('in 3 388') for _,_,p in it) and not any(p.startswith(('in 3 387 ','in 3 386 ')) for _,_,p in it): continue
    key=hash(tuple(p for _,_,p in it if p.startswith('in 3 38'))[:40])
    if key in seen: continue
    seen.add(key)
    print(f'##### file {fi} day-stamp {os.path.getmtime(path):.0f}')
    def flush():
        global_=[m for m in mons.values()]
        if not global_: return
        print(f'-- map {mapv} team(rdlst) {members} players seen {len(pl)}')
        for dt,s in ev: print('   ev',dt,s)
        g=collections.defaultdict(list)
        for m in global_: g[(m['dt'],m['v'])].append(m)
        for (dt,v),ms in sorted(g.items(),key=lambda x:(x[0][0] if x[0][0] is not None else -1,x[0][1])):
            for m in ms:
                if m['b'] or m['st'] or dt and dt>2:
                    print(f"   {dt}s v{v} at {m['x']},{m['y']} boss% {m['bh']} hp%in {m['hp']} blows {dict(m['b'])} st {sorted(m['st'])[-3:]} died {m['dead']} in(tail) {m['tail']}")
    for t,snd,p in it:
        if snd: continue
        a=p.split(' '); h=a[0]
        try:
            if h=='c_map' and a[-1]!='0':
                flush(); mons={}; pl=set(); ev=[]; mapv=num(a[2]); enter=t
            dt=None if t is None or enter is None else (t-enter)%86400
            if h=='rdlst' or h=='rdlstf': members=len(a)-4
            elif h=='in' and a[1]=='1': pl.add(a[4] if len(a)>4 else '')
            elif h=='in' and a[1]=='3' and a[2] in V:
                mons[a[3]]=dict(v=a[2],x=a[4],y=a[5],hp=a[7],dt=dt,bh=bosshp,b=collections.Counter(),st=set(),dead=None,tail=' '.join(a[8:30]))
            elif h=='su' and a[3]=='3' and a[4] in mons:
                m=mons[a[4]]; m['b'][num(a[13])]+=1
                if a[11]=='0': m['dead']=dt
                if m['v']=='388': bosshp=num(a[12])
            elif h=='st' and a[1]=='3' and a[2] in mons:
                mons[a[2]]['st'].add((num(a[3]),num(a[5]),num(a[7])))
            elif h in('msgi','msgi2','rboss','evnt') and mons and h!='rboss': ev.append((dt,' '.join(a[:6])))
        except IndexError: pass
    flush()
