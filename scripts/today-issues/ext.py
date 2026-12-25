# usage: extract.py out.csv files...   Reads game captures, writes one anonymous line per monster hit on the
# capturing player or their own pets/partners. No names, no ids.
import sys,re,csv,io,json,os,zlib
def lines(path):
    with open(path,'rb') as f:
        for raw in f:
            if not KEEP.search(raw): continue
            s=raw.decode('latin-1').rstrip('\r\n')
            if s.startswith('{'):
                try: j=json.loads(s)
                except Exception: continue
                if str(j.get('Direction') or '').startswith('Send'): continue
                r=j.get('Raw') or ''
                yield r.rstrip('\r\n'); continue
            m=re.match(r'^(?:\[[^\]]*\]\s*)*',s); p=s[m.end():]
            if '[Client]' in s[:m.end()] or '[Send]' in s[:m.end()]: continue
            p=re.sub(r'^\d+[ \t]+(?=[a-z_]+\d? )','',p) if re.match(r'^\d+[ \t]',p) else p
            yield p.lstrip('\t ')
def num(x):
    try: return int(x)
    except: return -9999
HDR='file seq mvnum skill hitmode stype damage alive hppct hp maxhp tkind tvnum tlevel thero dup def dodge ddef ddodge mdef fire water light dark elem erate cls buffs mbuffs morph dist map mlv'.split()
KEEP=re.compile(rb'(?:^|[\s"\]])(?:c_info|cond|lev|sc|sc_p|sc_n|pairy|in|mv|at|tp|c_map|c_mode|bf|bf_e|su|st) ')
def work(a):
    fi,path=a; rows=[]
    mon={}; me=None; lev=hero=cls=morph=-1; sc=None; fairy=(0,0); mates={}; bufs={}; pos={}; seq=0; n=0; mp=0; ml={}; kl={}
    for l in lines(path):
        t=l.split(' '); h=t[0]
        try:
            if h=='c_info':
                i=next((i for i in range(5,len(t)-9) if t[i].isdigit() and len(t[i])>=4),None)
                if i: me=t[i]; cls=num(t[i+5]); morph=num(t[i+8])
            elif h=='cond' and t[1]=='1' and me is None: me=t[2]
            elif h=='lev': lev=num(t[1]); hero=num(t[10]) if len(t)>10 else -1
            elif h=='sc': sc=[num(x) for x in t[1:25]]
            elif h=='pairy' and t[1]=='1' and t[2]==me: fairy=(num(t[4]),num(t[5]))
            elif h=='sc_p': mates[t[3]]=(num(t[2]),num(t[4]),[num(x) for x in t[14:25]])
            elif h=='sc_n': mates[t[3]]=(num(t[2]),num(t[4]),[num(x) for x in t[20:31]])
            elif h=='in' and t[1]=='3': mon[t[3]]=num(t[2]); pos['3',t[3]]=(num(t[4]),num(t[5])); bufs.pop(('3',t[3]),None)
            elif h=='in' and t[1]=='2': pos['2',t[3]]=(num(t[4]),num(t[5]))
            elif h=='mv': pos[t[1],t[2]]=(num(t[3]),num(t[4]))
            elif h=='at' and t[1]==me: pos['1',me]=(num(t[3]),num(t[4]))
            elif h=='tp': pos[t[1],t[2]]=(num(t[3]),num(t[4]))
            elif h=='st' and t[1]=='3':
                ml[t[2]]=num(t[3]); kl[mp,mon.get(t[2],-1)]=num(t[3])
            elif h=='c_map': mp=num(t[2]); ml={}; mon={}; bufs={k:v for k,v in bufs.items() if k[0]!='3'}; pos={}
            elif h=='c_mode' and t[1]=='1' and t[2]==me: morph=num(t[3])
            elif h in('bf','bf_e'):
                k=(t[1],t[2]); a=t[3].split('.'); b=bufs.setdefault(k,{})
                cid=a[1]
                if len(a)>2 and a[2]=='0' : b.pop(cid,None)
                else: b[cid]=t[4] if len(t)>4 else ''
            elif h=='su' and t[1]=='3' and me and len(me)>=5:
                seq+=1
                tk,tid=t[3],t[4]
                if tk=='1' and tid==me and sc:
                    d=sc[14:24]; e=fairy; tv=0; tl=lev; kind='P'
                elif tk=='2' and tid in mates:
                    tv,tl,m=mates[tid]; d=m[0:6]+m[7:11]; e=(m[6],0); kind='M'
                else: continue
                v=mon.get(t[2],-1)
                p1,p2=pos.get(('3',t[2])),pos.get((tk,tid))
                dist=max(abs(p1[0]-p2[0]),abs(p1[1]-p2[1])) if p1 and p2 else -1
                key=zlib.crc32(l.encode('latin-1'))
                b=lambda k:'|'.join(f'{c}:{lv}' for c,lv in sorted(bufs.get(k,{}).items()))
                rows.append((key,[fi,seq,v,t[5],t[14],t[15],t[13],t[11],t[12],t[16] if len(t)>16 else '',t[17] if len(t)>17 else '',kind,tv,tl,hero if kind=='P' else 0]+d+[e[0],e[1],cls,b((tk,tid)),b(('3',t[2])),morph if kind=='P' else 0,dist,mp,ml.get(t[2],-1)])); n+=1
        except (IndexError,ValueError): continue
    for k,r in rows:
        if r[-1]<0: r[-1]=kl.get((r[-2],r[2]),-1)
    return fi,path,n,rows
if __name__=='__main__':
    import multiprocessing as mp, gzip, collections
    files=[]
    for a in sys.argv[2:]:
        if os.path.isdir(a):
            for r,_,fs in os.walk(a): files+=[os.path.join(r,f) for f in fs if f.lower().endswith(('.txt','.log','.jsonl'))]
        else: files.append(a)
    order=sorted(enumerate(files),key=lambda x:-os.path.getsize(x[1]))
    seen={}; tot=0; res={}
    with mp.Pool(max(2,(os.cpu_count() or 4)-2)) as p:
        for fi,path,n,rows in p.imap_unordered(work,order): res[fi]=(path,rows)
    per=collections.Counter()
    with gzip.open(sys.argv[1],'wt',newline='') as g:
        out=csv.writer(g); out.writerow(HDR)
        for fi in sorted(res):
            path,rows=res[fi]; n=0
            for key,row in rows:
                if seen.setdefault(key,fi)!=fi: continue   # the same line kept by another copy of the capture
                out.writerow(row); n+=1
            tot+=n; per[os.path.basename(os.path.dirname(path))]+=n
    print('files',len(files),'total',tot,'bytes',os.path.getsize(sys.argv[1])); print(per)
