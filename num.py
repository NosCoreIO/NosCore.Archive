#!/usr/bin/env python3
"""Numbers only (no names, no ids). usage: num.py <outdir> <folder>... ; reads recordings, writes tsv/jsonl into outdir"""
import sys,re,os,hashlib,json
from collections import Counter,defaultdict,deque
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(Client|Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t([RS])\s*\tW\s*\t)(.+)$')
I=lambda s:int(s) if re.fullmatch(r'-?\d+',s) else None
def work(fn):
    rows=0;day=0;lt=None;me=None;lvl=0;mp=0;morph=0;hp=mhp=mn=mmn=0
    pos={};vn={};cards=defaultdict(dict);sus=deque(maxlen=40);inv={}
    V=[];VC=Counter();area=Counter();targets=Counter();drops={};D=[];DC=Counter();spl=None;SP=Counter();mysu=0;kills=0
    CH=Counter();cc={};burst=None;use=None;snack=[];S=[];diedat={};mpc=Counter();lastmp=None;pend=None;lastu=None
    levels={}
    def flush(b):
        if not b: return
        (ct,cid,sk,t0,hits,anchor)=b
        ids={h for h,_ in hits};n=len(ids);who='me' if cid==me and ct=='1' else 'k'+ct
        targets[(sk,who,n)]+=1
        cp=pos.get((ct,cid));tp=pos.get(anchor)
        if n<1: return
        for name,p in(('caster',cp),('target',tp)):
            if not p or t0-p[2]<1.5 and not(cid==me and name=='caster'): continue
            for k,q in list(pos.items()):
                if k[0]!='3' or t0-q[2]<1.5 or k in b_dead: continue
                if ct=='3' : continue
                dx,dy=abs(q[0]-p[0]),abs(q[1]-p[1])
                if dx>14 or dy>14: continue
                if name=='target' and k==anchor: continue
                area[(sk,name,vn.get(k,0),max(dx,dy),min(dx,dy),int(k in ids))]+=1
    b_dead=set()
    try: fh=open(fn,encoding='latin1')
    except OSError: return None
    for l in fh:
        try:
            m=LINE.match(l.rstrip('\r\n '))
            if not m: continue
            g=m.groups();b=0 if g[4] else 5
            t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
            if lt is not None and lt-t>43200: day+=86400
            lt=t;t+=day;c=g[b+4] in('Client','S');f=g[10].split(' ');rows+=1
            if burst and t-burst[3]>.08: flush(burst);burst=None
            if c:
                if f[0].isdigit() and len(f)>1: f=f[1:]
                h=f[0]
                if h=='walk' and len(f)>2 and I(f[1]) is not None and me: pos[('1',me)]=(int(f[1]),int(f[2]),t)
                elif h=='u_i' and len(f)>4:
                    v=inv.get((f[3],f[4]));lastu=(t,v)
                    if v: snack=[x for x in snack if t-x[0]<40]+[[t,v,hp,mhp,mn,mmn,[]]];S.append(snack[-1])
                continue
            h=f[0];n=len(f)
            if h=='c_info' and n>6 and f[6].isdigit(): me=f[6]
            elif h=='at' and n>4:
                me=f[1];mp=f[2];keep=cards.get(('1',me),{});pos.clear();vn.clear();drops.clear();b_dead.clear();burst=None
                cards.clear();cards[('1',me)]=keep;pos[('1',me)]=(int(f[3]),int(f[4]),t)
            elif h=='lev' and n>1: lvl=I(f[1]) or lvl
            elif h=='c_mode' and n>3 and f[2]==me: morph=f[3]
            elif h in('inv','ivn') and n>1:
                for x in f[2:]:
                    q=x.split('.')
                    if len(q)>1 and q[1] not in('-1','0'): inv[(f[1],q[0])]=q[1]
            elif h=='in' and n>6:
                if f[1] in('2','3','9'):
                    k=(f[1],f[3]);vn[k]=f[2]
                    if I(f[4]) is not None and I(f[5]) is not None: pos[k]=(int(f[4]),int(f[5]),t-9)
                    b_dead.discard(k)
                elif f[1]=='1' and I(f[5]) is not None and I(f[6]) is not None: pos[('1',f[4])]=(int(f[5]),int(f[6]),t-9)
            elif h=='mv' and n>4 and I(f[3]) is not None: pos[(f[1],f[2])]=(int(f[3]),int(f[4]),t)
            elif h=='tp' and n>4 and I(f[3]) is not None: pos[(f[1],f[2])]=(int(f[3]),int(f[4]),t)
            elif h=='guri' and n>5 and f[1]=='3' and I(f[4]) is not None and I(f[5]) is not None: pos[(f[2],f[3])]=(int(f[4]),int(f[5]),t)
            elif h=='out' and n>2:
                k=(f[1],f[2]);pos.pop(k,None);cards.pop(k,None)
                if f[1]=='9' and f[2] in drops:
                    d=drops.pop(f[2])
                    if d[3] is None: D.append([d[0],'out',round(t-d[1],1),d[2],mp])
            elif h=='die' and n>4: b_dead.add((f[1],f[2]));cards.pop((f[1],f[2]),None);diedat[(f[1],f[2])]=t
            elif h=='drop' and n>7:
                drops[f[2]]=[f[1],t,int(f[5]) if I(f[5]) else 0,None]
                # scatter from the monster that fell last
                z=[(t-u,k) for k,u in diedat.items() if t-u<.5]
                if z:
                    k=min(z)[1];p=pos.get(k)
                    if p and t-p[2]>1.5: DC[('scatter',max(abs(p[0]-int(f[3])),abs(p[1]-int(f[4]))))]+=1
                DC[('owner','none' if f[7] in('-1','0') else 'me' if f[7]==me else 'other')]+=1
            elif h=='get' and n>3:
                d=drops.get(f[3])
                if d: d[3]=1;D.append([d[0],'get '+f[1]+(' me' if f[2]==me else ''),round(t-d[1],1),d[2],mp])
            elif h=='sp' and n>3 and I(f[1]) is not None:
                v=(int(f[1]),int(f[3]))
                if spl: SP[(v[0]-spl[0] if abs(v[0]-spl[0])<99999 else 'B',v[1]-spl[1],min(mysu,9),min(kills,9),morph,lvl//10*10)]+=1
                spl=v;mysu=kills=0
            elif h=='stat' and n>4:
                a=[I(x) for x in f[1:5]]
                if None in a: continue
                for x in snack:
                    if t-x[0]<40 and len(x[6])<24: x[6].append([round(t-x[0],1),a[0]-hp,a[2]-mn])
                if pend and t-pend[0]<.25 and a[3]==mmn and a[2]<=mn: mpc[(pend[1],lvl,mn-a[2],mmn)]+=1
                if pend: pend=None
                hp,mhp,mn,mmn=a
            elif h=='ct' and n>7:
                cc[(f[1],f[2])]=(t,f[7],(f[3],f[4]))
                if f[1]=='1' and f[2]==me: pend=(t,f[7])
            elif h=='su' and n>14:
                k=(f[1],f[2]);q=(f[3],f[4]);sk=f[5];mine=f[1]=='1' and f[2]==me
                sus.append((t,k,q,sk))
                if n>17 and I(f[17]): levels[q]=(int(f[16]),int(f[17]))
                if mine:
                    mysu+=1;a=cc.get(k)
                    if not(a and a[1]==sk and t-a[0]<4): pend=(t,sk)
                if f[11]=='0':
                    if mine: kills+=1
                    b_dead.add(q);diedat[q]=t
                if burst and burst[0]==f[1] and burst[1]==f[2] and burst[2]==sk: burst[4].append((q,f[14]))
                else:
                    flush(burst);a=cc.get(k)
                    burst=(f[1],f[2],sk,t,[(q,f[14])],a[2] if a and a[1]==sk and t-a[0]<4 else q)
                if f[1]=='1' and f[3]=='3' and f[11]=='1' and f[14] not in('1','4','7'): CH[(sk,vn.get(q,0),'#')]+=1
            elif h=='bf' and n>4:
                q=f[3].split('.');k=(f[1],f[2])
                if len(q)==3:
                    d=I(q[2]) or 0
                    if d==0: cards[k].pop(q[1],None)
                    else:
                        cards[k][q[1]]=(t,t+(d/10 if d>0 else 1e6),I(f[4]) or 0)
                        if f[1]=='1' and f[2]!=me: levels[k]=levels.get(k,(0,0))
                        if f[1]=='3':
                            for x in reversed(sus):
                                if t-x[0]>.3: break
                                if x[2]==k and x[1][0]=='1': CH[(x[3],vn.get(k,0),q[1])]+=1;break
            elif h in('rc','dm') and n>3 and I(f[3]) is not None:
                k=(f[1],f[2]);who='me' if k==('1',me) else k[0]
                s=[x for x in sus if t-x[0]<.15 and (x[2]==k or x[1]==k)]
                s=s[-1] if s else None
                act=sorted((int(i),round(t-a,1),lv) for i,(a,e,lv) in cards.get(k,{}).items() if e>t-.3 and i.isdigit())
                sk=(s[3],'to' if s[2]==k else 'by','me' if s[1]==('1',me) else 'k'+s[1][0]) if s else None
                g2=(h,who,sk,tuple(a[0] for a in act))
                VC[(h,who,'su' if s else 'free')]+=1
                if VC[g2]<25:
                    VC[g2]+=1
                    l2=levels.get(k)
                    V.append([h,who,int(vn.get(k,0) or 0),lvl if who=='me' else 0,mhp if who=='me' else (l2[1] if l2 else 0),hp if who=='me' else (l2[0] if l2 else 0),int(f[3]),sk,act,mp,lastu[1] if lastu and t-lastu[0]<.6 else 0,lvl])
        except(ValueError,IndexError): continue
    VC={k:v for k,v in VC.items() if len(k)==3}
    S=[[x[1]]+x[2:6]+[x[6]] for x in S if x[6]]
    return rows,V,VC,area,targets,D,DC,SP,CH,S[:400],mpc
def main():
    out=sys.argv[1];os.makedirs(out,exist_ok=True);seen=set();u=[]
    for p in sys.argv[2:]:
        for d,_,fs in os.walk(p):
            for x in fs:
                if x.lower().endswith(('.txt','.log')):
                    fn=os.path.join(d,x)
                    try:
                        with open(fn,'rb') as z: q=z.read(60000)
                    except OSError: continue
                    if len(q)<3000: continue
                    h=hashlib.md5(q).hexdigest()
                    if h not in seen: seen.add(h);u.append(fn)
    u.sort(key=os.path.getsize,reverse=True)
    C={k:Counter() for k in('VC','area','targets','DC','SP','CH','mpc')};nf=nr=0
    fv=open(os.path.join(out,'vit.jsonl'),'w');fd=open(os.path.join(out,'drops.jsonl'),'w');fs=open(os.path.join(out,'use.jsonl'),'w')
    VK=Counter()
    with Pool(10) as pool:
        for i,r in enumerate(pool.imap_unordered(work,u,1)):
            if not r or r[0]<50: continue
            nf+=1;nr+=r[0]
            for v in r[1]:
                k=(v[0],v[1],str(v[7]),tuple(a[0] for a in v[8]))
                VK[k]+=1
                if VK[k]<=60: fv.write(json.dumps([i]+v,separators=(',',':'))+'\n')
            for v in r[5]: fd.write(json.dumps(v,separators=(',',':'))+'\n')
            for v in r[9]: fs.write(json.dumps(v,separators=(',',':'))+'\n')
            for k,v in zip(('VC','area','targets','DC','SP','CH','mpc'),(r[2],r[3],r[4],r[6],r[7],r[8],r[10])): C[k].update(v)
    for x in(fv,fd,fs): x.close()
    for k,c in C.items():
        with open(os.path.join(out,k+'.tsv'),'w') as o:
            for a,b in sorted(c.items(),key=lambda x:str(x[0])): o.write('\t'.join(str(y) for y in a)+'\t%d\n'%b)
    import gzip,base64
    names=[x for x in sorted(os.listdir(out)) if x.endswith(('.tsv','.jsonl'))]
    z=base64.b64encode(gzip.compress(b''.join(('@@%s %d\n'%(x,os.path.getsize(os.path.join(out,x)))).encode()+open(os.path.join(out,x),'rb').read() for x in names),9)).decode()
    open(os.path.join(out,'pack.txt'),'w').write(z)
    print(nf,'files',nr,'lines',{x:os.path.getsize(os.path.join(out,x))//1024 for x in sorted(os.listdir(out))})
if __name__=='__main__': main()
