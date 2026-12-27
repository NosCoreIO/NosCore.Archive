#!/usr/bin/env python3
"""Second look at rolled values. Numbers only. usage: vals2.py <game8.json> <opts.json> <outdir> <folder>..."""
import sys,os,json,re,hashlib
from collections import Counter,defaultdict
from multiprocessing import Pool
import vals
def heal(fn):
    c=Counter();me=lv=mx=None;b={}
    try: fh=open(fn,encoding='latin1')
    except OSError: return c
    for l in fh:
        if not any(k in l for k in('lev ','stat ','c_info ',' rc ','\trc ','.621.')): continue
        m=vals.LINE.match(l.rstrip('\r\n '))
        if not m: continue
        f=m.groups()[10].split(' ')
        try:
            if f[0]=='c_info': me=f[6]
            elif f[0]=='lev': lv=(int(f[1]),int(f[3]),int(f[10]))
            elif f[0]=='stat': mx=int(f[2])
            elif f[0]=='bf' and '.621.' in f[3]:
                if f[1]=='1' and f[2]==me: b=None if f[3].endswith('.0') else f[4]
            elif f[0]=='rc' and f[1]=='1' and f[2]==me and b and mx and int(f[3])/mx>.1: c[(lv,b,round(int(f[3])/mx,4),mx)]+=1
        except(ValueError,IndexError): continue
    return c
def one(fn): return vals.work(fn),heal(fn)
AT=[(10,1),(28,2),(88,3),(168,4),(268,5),(334,6),(383,7),(391,8),(400,9),(410,10),(425,3),(481,4),(486,5)]
DE=[(10,1),(48,2),(81,3),(161,4),(236,5),(290,6),(360,7),(400,8),(410,10),(425,3),(481,4),(486,5)]
EL=[(20,1),(40,2),(70,3),(110,4),(210,5),(270,6),(410,7),(425,3),(481,4),(486,5)]
HP=[(10,1),(50,2),(110,3),(150,4),(200,5),(260,6),(330,7),(410,8),(425,3),(481,4),(486,5)]
UP=[0,5,10,15,20,28,36,46,56,68,80,95,110,128,148,173,188,203,218,233,249]
def cost(B,l):
    p=0;fr=0;L=0
    for to,c in B:
        n=(to-fr)//c
        if l<=L+n: return p+(l-L)*c,c-1 if l<L+n else 0
        L+=n;p=to;fr=to
    return p,0
def main():
    I={int(k):v for k,v in json.load(open(sys.argv[1]))['I'].items()};O=json.load(open(sys.argv[2]));out=sys.argv[3];os.makedirs(out,exist_ok=True)
    seen=set();u=[]
    for p in sys.argv[4:]:
        for d,_,fs in os.walk(p):
            for x in fs:
                if x.lower().endswith(('.txt','.log')):
                    fn=os.path.join(d,x)
                    try:
                        with open(fn,'rb') as z: q=z.read(60000)
                    except OSError: continue
                    h=hashlib.md5(q).hexdigest()
                    if len(q)>=3000 and h not in seen: seen.add(h);u.append(fn)
    u.sort(key=os.path.getsize,reverse=True);items=set();mates=set();H=Counter()
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for r,h in pool.imap_unordered(one,u,1):
            if r: items|=r[1];mates|=r[2]
            H.update(h)
    ph=Counter();step=Counter();odd=set();opt=defaultdict(Counter);sh=defaultdict(Counter);spv=defaultdict(Counter);k3=set();fx=defaultdict(set);done=set();e9=set()
    for s in items:
        q=s.split(' ')
        try:
            if q[0]=='slinfo':
                a=[int(x) if vals.num.match(x) else x for x in q[1:]]
                if len(a)<44: continue
                st=a[35];t=sum(a[36:44]);k=(a[1],tuple(a[36:44]))
                if k not in done:
                    done.add(k)
                    if st==100: ph[t]+=1
                    elif st>80: step[(st-80,t-100)]+=1
                k=(a[1],a[3],a[27])+tuple(a[22:27])
                if k not in done and a[27]<=20:
                    done.add(k);free,at,de,el,hp=a[22:27]
                    c=[cost(B,l) for B,l in((AT,at),(DE,de),(EL,el),(HP,hp))]
                    lo=free+sum(x[0] for x in c);hi=lo+sum(x[1] for x in c);have=max(0,a[3]-20)*3+UP[a[27]]
                    spv[a[27]]['ok' if lo<=have<=hi else 'under %d'%(have-hi) if have>hi else 'over %d'%(lo-have)]+=1
                    if not lo<=have<=hi: spv['rows'][' '.join(map(str,(a[3],a[27],free,at,de,el,hp,lo,hi,have)))]+=1
                continue
            t=int(q[1]);v=abs(int(q[2]));it=I.get(v)
            if t in(0,1,2,5) and it:
                n=t==2;a=q[3:];r=int(a[0]);own=int(a[9 if n else 12])
                x=[int(a[4+i])-it[8+i] for i in range(3)]+[int(a[7])-it[11]] if n else [int(a[4])-it[3],int(a[5])-it[4],int(a[6])-it[5]]
                tot=sum(x) if n else x[0]+x[2]
                if r and (not it[1] or r==7 and tot==215): odd.add((v,r,int(a[1]),it[0],int(a[3]),own,tot))
                cnt,L=(int(y) for y in (a[12:14] if n else a[15:17]));rest=a[14 if n else 17:][:cnt];k=(v,tuple(rest))
                if k in done: continue
                done.add(k)
                for y in rest:
                    w=[int(z) for z in y.split('.')]
                    if len(w)>3 and w[3]: continue
                    g=w[0]-12 if n else w[0];K='A' if n else 'W'
                    if it[1]: opt[(K+'h',g,w[1])][w[2]]+=1
                    else: sh[(K,g,w[1])][(w[2],L)]+=1
            elif t in(9,13): e9.add('%d '%t+' '.join(q[2:]))
            elif t==4 and it and it[2]!=10: k3.add(' '.join(q[2:]))
            elif t==4 and len(q)>9: fx[int(q[4])].add((q[2],)+tuple(q[5:11]))
        except(ValueError,IndexError): continue
    o=open(os.path.join(out,'a.txt'),'w')
    o.write('heals: (level job hero) card level share max * n\n'+'\n'.join('%s %d'%x for x in H.most_common(40))+'\n')
    o.write('perfection 100 totals: '+' '.join('%d:%d'%x for x in sorted(ph.items()))+'\nabove 80 (steps, points)*n: '+' '.join('%d/%d*%d'%(k+(n,)) for k,n in sorted(step.items()) if k[0]<7)+'\n')
    o.write('ordinary gear: vnum rare upgrade level shownlevel holding total\n'+'\n'.join(' '.join(map(str,x)) for x in sorted(odd))+'\n')
    o.write('champion options outside the table: kind grade type table n | value*n\n')
    for k,c in sorted(opt.items()):
        tb=O[k[0]][k[1]].get(str(k[2])) if k[1]<len(O[k[0]]) else None;lo,hi=min(c),max(c)
        if not tb or lo<tb[0] or hi>tb[1] or sum(c.values())>40 and (lo>tb[0] or hi<tb[1]): o.write('%s %d %d %s %d | %s\n'%(k[0],k[1],k[2],tb,sum(c.values()),' '.join('%d*%d'%x for x in sorted(c.items()))))
    o.write('ordinary shells: kind grade type table | value@level*n\n')
    for k,c in sorted(sh.items()): o.write('%s %d %d %s | %s\n'%(k[0],k[1],k[2],O[k[0]][k[1]].get(str(k[2])) if k[1]<len(O[k[0]]) else None,' '.join('%d@%d*%d'%(x+(n,)) for x,n in sorted(c.items()))))
    o.write('sp points by upgrade\n')
    for k,c in sorted(spv.items(),key=str):
        if k!='rows': o.write('+%s %s\n'%(k,c.most_common(8)))
    o.write('sp rows outside (level upgrade free a d e h min max have)\n'+'\n'.join(x for x,_ in sorted(spv['rows'].items())[:60])+'\n');o.close()
    o=open(os.path.join(out,'b.txt'),'w')
    pets={}
    for m in mates:
        if m[0]=='p':
            k=m[:4]+(m[9],);z=(int(m[-2]),int(m[-1]))+m
            if k not in pets or z<pets[k]: pets[k]=z
    o.write('pets (vnum level, attack.. , hp mp), lowest hp\n'+'\n'.join(' '.join(x[3:]) for x in sorted(pets.values(),key=lambda x:(int(x[3]),int(x[4]))))+'\n')
    ca=defaultdict(Counter)
    for x in k3:
        w=[int(y) for y in re.split(r'[ .]',x) if re.fullmatch(r'-?\d+',y)]
        
        for i in range(w[4]):
            if len(w)>8+3*i: ca[(w[6+3*i],w[7+3*i])][w[8+3*i]]+=1
    o.write('cellon (type level): n min max\n'+'\n'.join('%d %d: %d %d %d'%(k+(sum(c.values()),min(c),max(c))) for k,c in sorted(ca.items()))+'\njewel samples: '+' ; '.join(sorted(k3,key=len)[-8:])+'\n')
    o.write('fairy rate: samples of (vnum, next 6 fields)\n'+'\n'.join('%d %s'%(k,sorted(x)[:3]) for k,x in sorted(fx.items()))+'\n')
    o.write('beads\n'+'\n'.join(sorted(e9)[:80])+'\n');o.close()
    for x in('a.txt','b.txt'): print(x,os.path.getsize(os.path.join(out,x)))
if __name__=='__main__': main()
