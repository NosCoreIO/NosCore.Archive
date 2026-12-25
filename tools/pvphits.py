# usage: pvphits.py folders...   Prints blows between players only: totals per map, then one line per fight and skill.
# No names, no ids: an opponent is a two-byte hash.
import sys,re,json,os,zlib,gzip,collections
KEEP=re.compile(rb'(?:^|[\s"\]])(?:c_info|cond|lev|sc|pairy|in|mv|at|pinit|tp|c_map|c_mode|bf|bf_e|su|equip|slinfo|e_info|vb|st|stp|ct|walk) ')
def lines(path):
    with open(path,'rb') as f:
        for raw in f:
            if not KEEP.search(raw): continue
            s=raw.decode('latin-1').rstrip('\r\n')
            if s.startswith('{'):
                try: j=json.loads(s)
                except Exception: continue
                r=j.get('Raw') or ''
                if str(j.get('Direction') or '').startswith('Send') and not re.sub(r'^\d+ ','',r).startswith('walk '): continue
                yield re.sub(r'^\d+ (?=walk )','',r); continue
            m=re.match(r'^(?:\[[^\]]*\]\s*)*',s); p=s[m.end():]
            if ('[Client]' in s[:m.end()] or '[Send]' in s[:m.end()]) and not re.match(r'^\s*(?:\d+[ \t]+)?walk ',p): continue
            m2=re.match(r'^[\d:.]+\t([RS])\t\w*\t',p)
            if m2:
                q=p[m2.end():]
                if m2[1]=='S' and not re.match(r'^(?:\d+ )?walk ',q): continue
                p=re.sub(r'^\d+ (?=walk )','',q)
            elif re.match(r'^\d+[ \t]',p): p=re.sub(r'^\d+[ \t]+(?=[a-z_]+\d? )','',p)
            yield p.lstrip('\t ')
def num(x):
    try: return int(x)
    except: return -9999
def work(a):
    fi,path=a; rows=[]; einfo={}
    mon={}; me=None; lev=hero=cls=morph=-1; sc=None; fairy=[0,0]; bufs={}; pos={}; eq=''; sl=''; spup=0; hpp={}; n=0; seq=0; mp_=-1; grp=set()
    stl={}
    for l in lines(path):
        t=l.split(' '); h=t[0]
        try:
            if h=='c_info':
                i=next((i for i in range(5,len(t)-9) if t[i].isdigit() and len(t[i])>=4),None)
                if i: me=t[i]; cls=num(t[i+5]); morph=num(t[i+8]); spup=num(t[i+11]) if len(t)>i+11 else 0
            elif h=='cond' and t[1]=='1' and me is None: me=t[2]
            elif h=='lev': lev=num(t[1]); hero=num(t[10]) if len(t)>10 else -1
            elif h=='sc': sc=[num(x) for x in t[1:25]]
            elif h=='equip': eq=' '.join('.'.join(x.split('.')[:4]) for x in t[3:])
            elif h=='slinfo' and t[1]=='0': sl=' '.join(t[2:16]+['|']+t[25:45])
            elif h=='e_info' and t[1] in('0','1','2','5'):
                k=' '.join(t[1:5]); v=' '.join(t[1:40])
                einfo.setdefault(k,[]) if k not in einfo else None
                if v not in einfo[k] and len(einfo[k])<4: einfo[k].append(v)
            elif h=='pairy' and t[1]=='1' and t[2]==me: fairy=[num(t[4]),num(t[5])]
            elif h=='in' and t[1]=='3': mon[t[3]]=num(t[2]); pos['3',t[3]]=(num(t[4]),num(t[5])); bufs.pop(('3',t[3]),None); hpp[t[3]]=num(t[7])
            elif h=='in' and t[1]=='1':
                i=next((i for i in range(3,8) if t[i].isdigit() and len(t[i])>=4),None)
                if i: pos['1',t[i]]=(num(t[i+1]),num(t[i+2]))
            elif h=='walk' and me: pos['1',me]=(num(t[1]),num(t[2]))
            elif h=='st' and t[1]=='3': stl[t[2]]=[num(t[3]),num(t[4])]+[x for x in t[9:]]
            elif h=='mv': pos[t[1],t[2]]=(num(t[3]),num(t[4]))
            elif h=='at' and t[1]==me: pos['1',me]=(num(t[3]),num(t[4])); mp_=num(t[2])
            elif h=='pinit': grp={x.split('|')[1] for x in t[2:] if x.startswith('1|')}
            elif h=='tp': pos[t[1],t[2]]=(num(t[3]),num(t[4]))
            elif h=='c_map': mon={}; stl={}; bufs={k:v for k,v in bufs.items() if k==('1',me)}; pos={}; hpp={}
            elif h=='c_mode' and t[1]=='1' and t[2]==me: morph=num(t[3]); spup=num(t[4])
            elif h in('bf','bf_e'):
                k=(t[1],t[2]); a=t[3].split('.'); b=bufs.setdefault(k,{})
                if len(a)>2 and a[2]=='0': b.pop(a[1],None)
                else: b[a[1]]=t[4] if len(t)>4 else ''
            elif h=='vb':
                b=bufs.setdefault(('1',me),{})
                if t[2]=='0': b.pop(t[1],None)
                else: b[t[1]]='v'
            elif h=='su' and me:
                seq+=1
                if t[3]=='3':
                    prev=hpp.get(t[4],-1); hpp[t[4]]=num(t[12])
                if t[1]=='1' and t[2]==me and t[3]=='1' and t[4]!=me: kind='V'
                elif t[1]=='1' and t[3]=='1' and t[4]==me and t[2]!=me: kind='D'
                else: continue
                if not sc: continue
                p1,p2=pos.get((t[1],t[2])),pos.get((t[3],t[4]))
                dist=max(abs(p1[0]-p2[0]),abs(p1[1]-p2[1])) if p1 and p2 else -1
                bb=lambda k:'|'.join(f'{c}:{lv}' for c,lv in sorted(bufs.get(k,{}).items()))
                rows.append((zlib.crc32(l.encode('latin-1')),dict(f=fi,s=seq,k=kind,v=mon.get(t[4],-1) if t[3]=='3' else 0,
                  mp=mp_,gr=(t[4] if kind=='V' else t[2]) in grp,sk=num(t[5]),hm=num(t[14]),st=num(t[15]),d=num(t[13]),al=num(t[11]),hp=num(t[12]),ph=prev if t[3]=='3' else -1,
                  x=t[16:19],sc=sc,cl=cls,mo=morph,up=spup,lv=lev,he=hero,fa=fairy,eq=eq,sl=sl,b=bb(('1',me)),mb=bb((t[3],t[4])),
                  ob='' if kind!='D' else bb(('1',t[2])),ds=dist,an=num(t[7]),ml=stl.get(t[4],[-1,-1])[:2],ms='|'.join(stl.get(t[4],[0,0])[2:]) if t[3]=='3' else '',t=zlib.crc32(((t[4] if kind=='V' else t[2])+'x').encode())&0xffff)))
        except (IndexError,ValueError): continue
    return fi,path,rows,einfo
if __name__=='__main__':
    import multiprocessing as mp
    files=[]
    for a in sys.argv[2:]:
        if os.path.isdir(a):
            for r,_,fs in os.walk(a): files+=[os.path.join(r,f) for f in fs if f.lower().endswith(('.txt','.log','.jsonl'))]
        else: files.append(a)
    order=sorted(enumerate(files),key=lambda x:-os.path.getsize(x[1]))
    res={}; seen={}; per=collections.Counter()
    with mp.Pool(max(2,(os.cpu_count() or 4)-2)) as p:
        for fi,path,rows,ei in p.imap_unordered(work,order): res[fi]=(path,rows,ei)
    R=[]; E={}
    for fi in sorted(res):
        path,rows,ei=res[fi]
        for key,r in rows:
            if seen.setdefault(key,fi)==fi: R.append(r)
        for k,v in ei.items(): E.setdefault(k,[]).extend(x for x in v if x not in E.get(k,[]))
    print('files',len(files),'rows',len(R))
    c=collections.Counter((r['mp'],r['k'],r['hm'],r['d']>0,r['gr']) for r in R)
    print('## map kind hitmode damage ingroup n')
    for k,v in sorted(c.items(),key=lambda x:-x[1])[:80]: print(*k,v)
    g=collections.defaultdict(list)
    hot={(r['f'],r['t']) for r in R if r['d']>0}
    for r in R:
        if (r['f'],r['t']) in hot: g[r['f'],r['mp'],r['k'],r['t'],r['sk'],r['cl'],r['mo'],r['lv'],r['he'],tuple(r['sc']),tuple(r['fa']),r['eq'],r['b'],r['mb'] if r['k']=='V' else r['ob']].append(r)
    print('## fights',len(hot),'groups',len(g)); out=set()
    for k,L in sorted(g.items(),key=lambda x:-len(x[1]))[:int(os.environ.get('TOP','400'))]:
        by=collections.defaultdict(list)
        for r in L: by[r['hm']].append(r['d'])
        print(json.dumps(dict(f=k[0],map=k[1],k=k[2],t=k[3],sk=k[4],cl=k[5],mo=k[6],lv=k[7],he=k[8],sc=k[9],fa=k[10],eq=k[11],b=k[12],ob=k[13],n=len(L),ds=sorted({r['ds'] for r in L})[:6],hits={h:sorted(v)[:40] for h,v in by.items()}),separators=(',',':')))
        for p in k[11].split():
            q=p.split('.'); 
            if len(q)>3 and q[0] in('0','1','5'): out.add((q[1],q[2],q[3]))
    print('## gear')
    for k,v in sorted(E.items()):
        a=k.split()
        if (a[1],a[2],a[3]) in out: print(*v[:3],sep='\n')
