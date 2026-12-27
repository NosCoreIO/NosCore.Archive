#!/usr/bin/env python3
"""Rolled and computed values of items, cards, mates and monsters. Numbers only: no names, no ids of players.
usage: vals.py <game8.json> <outdir> <folder>..."""
import sys,re,os,hashlib,json
from collections import Counter,defaultdict
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(Client|Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t([RS])\s*\tW\s*\t)(.+)$')
KEY=re.compile(r'e_info |slinfo |sc_p |sc_n |delay |u_i |rc |bf |lev |stat | c_info|c_info ')
num=re.compile(r'^-?\d+$')
def work(fn):
    items=set();mates=set();mon=set();delay=Counter();c621=[];rows=0
    inv={};lastui=None;lv=None;me=None;b621={};lastc=None;hp={}
    try: fh=open(fn,encoding='latin1')
    except OSError: return None
    for l in fh:
        rows+=1
        if not (KEY.search(l) or ' inv ' in l or '\tinv ' in l or 'ivn ' in l): continue
        m=LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5;t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
        c=g[b+4] in('Client','S');p=g[10];f=p.split(' ')
        try:
            if c:
                if f[0].isdigit() and len(f)>1: f=f[1:]
                if f[0]=='u_i' and len(f)>4: lastui=(t,inv.get((f[3],f[4])),f[5] if len(f)>5 else '')
                continue
            h=f[0]
            i=p.find('e_info ')
            if i>=0:
                q=p[i:].split(' ')
                if q[1]=='10':
                    mon.add(tuple(q[2:26]))
                else: items.add(' '.join(x for x in q if '@' not in x))
            i=p.find('slinfo ')
            if i>=0 and p[i-1:i]!='p' and (i==0 or p[i-1]==' ' or p[i-1]=='}'): items.add(p[i:])
            if h=='sc_p' and len(f)>31: mates.add(('p',f[2],f[4])+tuple(f[7:25])+(f[26],f[28]))
            elif h=='sc_n' and len(f)>36: mates.add(('n',f[2],f[4])+tuple(f[7:11])+tuple(f[13:31])+(f[32],f[34],f[38]))
            elif h=='c_info' and len(f)>6: me=f[6]
            elif h=='lev' and len(f)>10: lv=(f[1],f[10])
            elif h=='stat': hp=(f[1],f[2])
            elif h in('inv','ivn'):
                for x in f[2:]:
                    q=x.split('.')
                    if len(q)>1: inv[(f[1],q[0])]=q[1]
            elif h=='delay' and lastui and t-lastui[0]<.6: delay[(lastui[1],f[1],f[2])]+=1
            elif h=='bf' and len(f)>4 and '.621.' in f[3]: b621[(f[1],f[2])]=f[4]
            elif h=='rc' and (f[1],f[2]) in b621: c621.append((f[1],'me' if f[2]==me else 'x',b621[(f[1],f[2])],lv,f[3],hp if f[2]==me else None))
        except(ValueError,IndexError): continue
    return rows,items,mates,mon,delay,c621[:60]
def main():
    G=json.load(open(sys.argv[1]));out=sys.argv[2];os.makedirs(out,exist_ok=True);seen=set();u=[]
    for p in sys.argv[3:]:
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
    items=set();mates=set();mon=set();delay=Counter();c6=[];nf=nr=0
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for r in pool.imap_unordered(work,u,1):
            if not r: continue
            nf+=1;nr+=r[0];items|=r[1];mates|=r[2];mon|=r[3];delay.update(r[4]);c6+=r[5]
    print(nf,'files',nr,'lines',len(items),'items',len(mates),'mates',len(mon),'monsters')
    R=defaultdict(list)
    I={int(k):v for k,v in G['I'].items()};M={int(k):v for k,v in G['M'].items()}
    rt=defaultdict(Counter);share=defaultdict(lambda:[0]*5+[9]*4+[0]*4);neg=Counter();bad=[];sh=defaultdict(lambda:[0,-9.,9.,0,0]);sl=Counter();ru=defaultdict(Counter);ce=defaultdict(lambda:[0,10**9,0])
    fo=defaultdict(lambda:[0,10**9,0]);fx=set();sp=defaultdict(Counter);spx={};perf=defaultdict(lambda:[0]*11);kinds=Counter();fcount=Counter();crit=Counter();spb=set();done=set()
    for s in sorted(items):
        q=s.split(' ');
        try:
            if q[0]=='slinfo':
                a=[int(x) if num.match(x) else x for x in q[1:]]
                if len(a)<40: continue
                kinds['slinfo']+=1
                spx[(a[3],)]=a[19];k=(a[1],a[3],a[21]);
                if k in done: pass
                st=a[35];pts=a[36:44]
                if (k,tuple(pts)) not in done:
                    done.add((k,tuple(pts)));z=perf[min(st,100)//10*10];z[0]+=1;z[1]+=st;z[2]+=sum(pts)
                    for i,x in enumerate(pts): z[3+i]+=x
                    spb.add((a[3],a[27],a[22],a[23],a[24],a[25],a[26]))
                continue
            t=int(q[1]);kinds[t]+=1;v=int(q[2]);v=-v if v<0 else v
            it=I.get(v)
            def opts(L,kind):
                g=[]
                for o in L:
                    w=o.split('.')
                    gr,ty,val,up=int(w[0]),int(w[1]),int(w[2]),int(w[3]) if len(w)>3 else 0
                    g.append(gr)
                    yield gr,ty,val,up
            if t in(0,1,5,2):
                n=t==2;a=q[3:];r=int(a[0]);lvl=int(a[3])
                srar,own,cnt,slv=(int(x) for x in (a[10:14] if n else a[13:17]))
                rest=a[14:] if n else a[17:]
                key=(v,r)+tuple(a[4:9])+tuple(rest[:cnt])
                if key in done: continue
                done.add(key)
                if it and int(a[9 if n else 12])<=0:
                    L=(95+it[0]) if it[1] else it[0]
                    if n: d=[int(a[4+i])-it[8+i] for i in range(3)]+[int(a[7])-it[11]];hit=d[3];dm=d[:3]
                    else: dm=[int(a[4])-it[3],int(a[5])-it[4]];hit=int(a[6])-it[5];crit[(int(a[7])-it[6],int(a[8])-it[7])]+=1
                    tot=dm[0]+hit if not n else sum(dm)+hit
                    k=('A' if n else 'W','h' if it[1] else '',r)
                    rt[k+(it[0],)][tot]+=1
                    if not n and dm[0]!=dm[1]: bad.append((t,v,r,it[0],dm,hit))
                    x=[dm[0],hit] if not n else dm+[hit]
                    if r>=4 and tot>20:
                        z=share[(k[0],k[1],it[14],it[13])]
                        z[0]+=1
                        for i,y in enumerate(x): z[1+i]+=y/tot;z[5+i]=min(z[5+i],y/tot);z[9+i]=max(z[9+i],y/tot)
                    if r<0: neg[(v,r,tuple(x))]+=1
                if cnt:
                    gs=[]
                    for gr,ty,val,up in opts(rest[:cnt],n):
                        gs.append(gr-12 if n and gr>12 else gr);ab=abs(slv);
                        z=sh[('A' if n else 'W',gr,ty,'h' if it and it[1] else '',up if up==0 else ('+' if up>0 else '-')+str(abs(up)))]
                        z[0]+=1;z[1]=max(z[1],(val-.5)/ab) if ab else z[1];z[2]=min(z[2],(val+.5)/ab) if ab else z[2]
                        if ab: z[3]=max(z[3],ab);z[4]+=val/ab
                    sl[('A' if n else 'W','h' if it and it[1] else '',srar,tuple(sorted(gs)))]+=1
                rr=rest[cnt:]
                if len(rr)>3 and int(rr[2])>0:
                    for x in rr[3:3+int(rr[2])]:
                        w=[int(y) for y in x.split('.')];ru[(n,w[0],w[1],abs(w[4]))][(w[2],w[3])]+=1
            elif t==8 or t==9:
                R['e%d'%t].append(' '.join(q[2:]))
            elif t==4 or t==12:
                R['f%d'%t].append(' '.join(q[2:]))
                for x in q[4:]:
                    w=x.split('.')
                    if len(w)==3: z=fo[(int(w[1]),int(w[0]))];z[0]+=1;z[1]=min(z[1],int(w[2]));z[2]=max(z[2],int(w[2]))
                for x in q[4:]:
                    w=x.split('.')
                    if len(w)==3: z=fo[('raw',int(w[0]),int(w[1]))];z[0]+=1;z[1]=min(z[1],int(w[2]));z[2]=max(z[2],int(w[2]))
            else:
                for x in q[3:]:
                    w=x.split('.')
                    if len(w)==3: z=ce[(int(w[0]),int(w[1]))];z[0]+=1;z[1]=min(z[1],int(w[2]));z[2]=max(z[2],int(w[2]))
                R['k%d'%t].append(' '.join(q[2:]))
        except(ValueError,IndexError): continue
    def w(name,lines):
        with open(os.path.join(out,name),'w') as o: o.write('\n'.join(str(x) for x in lines)+'\n')
    out1=['kinds %s'%dict(kinds),'totals: kind hero rare | itemlevel:total*n']
    g=defaultdict(list)
    for k,c in sorted(rt.items()): g[k[:3]].append('%d:%s'%(k[3],','.join('%d*%d'%x if x[1]>1 else str(x[0]) for x in sorted(c.items()))))
    out1+=['%s%s r%d | %s'%(k+(' '.join(x),)) for k,x in g.items()]
    out1+=['shares kind hero attacktype class | n mean min max (damage,hit or close,distance,magic,dodge)']+['%s%s t%s c%s | %d | %s'%(k+(z[0],' '.join('%.2f/%.2f/%.2f'%(z[1+i]/z[0],z[5+i],z[9+i]) for i in range(4) if z[1+i]))) for k,z in sorted(share.items(),key=str)]
    out1+=['crit diffs %s'%crit.most_common(8),'unequal damage %s'%bad[:12],'negative %s'%neg.most_common(25)]
    w('1_rarity.txt',out1)
    w('2_shell.txt',['kind grade type hero upgrade | n lowBound highBound maxlevel mean (permille of level)']+['%s %d %d%s %s|%d %d %d %d %d'%(k[0],k[1],k[2],k[3],k[4],z[0],z[2]*1000,z[1]*1000,z[3],z[4]/z[0]*1000) for k,z in sorted(sh.items(),key=str) if z[1]>0 and k[4]==0])
    w('2b_shell_upgraded.txt',['%s %d %d%s %s|%d %d %d'%(k[0],k[1],k[2],k[3],k[4],z[0],z[2]*1000,z[1]*1000) for k,z in sorted(sh.items(),key=str) if z[1]>0 and k[4]!=0])
    w('3_slots.txt',['%s%s r%d %s %d'%(k[0],k[1],k[2],'.'.join(map(str,k[3])),n) for k,n in sorted(sl.items(),key=lambda x:(x[0][:3],-x[1]))])
    w('4_runes.txt',['%s %d.%d L%d %s'%('A' if k[0] else 'W',k[1],k[2],k[3],' '.join('%d/%d*%d'%(a,b,n) for (a,b),n in c.most_common(4))) for k,c in sorted(ru.items())])
    w('5_options.txt',['cellon type level n min max']+['%d %d %d %d %d'%(k+tuple(z)) for k,z in sorted(ce.items())]+['fairy (first second) n min max']+['%d %d %d %d %d'%(k[1:]+tuple(z)) for k,z in sorted(fo.items(),key=str) if k[0]=='raw'])
    w('6_sp.txt',['xp '+' '.join('%d:%s'%(k[0],x) for k,x in sorted(spx.items())),'perfection band | cards sumStone sumPoints | att def ele hp f w l d']+['%d | %s'%(k,' '.join(map(str,z))) for k,z in sorted(perf.items())]+['lvl upg free a d e h: '+' ; '.join(' '.join(map(str,x)) for x in sorted(spb))])
    mm=[]
    for r in sorted(mon):
        try: a=[int(x) for x in r]
        except ValueError: continue
        e=M.get(a[0]);
        if not e: continue
        df=[(i,a[1+i],e[i]) for i in range(22) if a[1+i]!=e[i]]
        mm.append('%d %s'%(a[0],' '.join('%d:%d/%d'%x for x in df) if df else 'ok'))
    w('7_monsters.txt',['field index: shown/ours']+mm)
    w('8_mates.txt',sorted({' '.join(x) for x in mates}))
    w('9_misc.txt',['delay item type ms: '+' ; '.join('%s %s %s*%d'%(k[0],k[2],k[1],n) for k,n in delay.most_common(150))]+['621: '+str(x) for x in sorted(set(map(str,c6)))[:60]])
    for k,L in R.items(): w('x_%s.txt'%k,sorted(set(L)))
    for x in sorted(os.listdir(out)): print(x,os.path.getsize(os.path.join(out,x)))
if __name__=='__main__': main()
