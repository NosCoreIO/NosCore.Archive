#!/usr/bin/env python3
"""Do cards show on the character sheet, unarmed sheets, specialist on/off, meals. Read-only. Numbers only.
usage: r11.py <cards.txt> <outdir> <folder>..."""
import sys,os,re,hashlib
from collections import Counter,defaultdict
from multiprocessing import Pool
import vals
STAT=set(open(sys.argv[1]).read().strip(',\n').split(','))
MEAL=set('2016 2017 2018 2019 2020 2021 2022 2023 2024 2025 2026 2027 2028 2029 2030 2031 2302 2327 2334 2335 2423 2737 1880'.split())
W=re.compile(r'(?:^|[ \t])(?:sc|equip|bf|lev|c_info|c_mode|stat|inv|ivn|u_i|slinfo|titinfo|su|rest|rc|rp|gp) ')
def work(fn):
    try: fh=open(fn,encoding='latin1')
    except OSError: return None
    me=cls=lv=hero=None;eq={};morph='0';usesp='0';cards={};inv={};title='0';last=None;hit=-99;sit='0'
    by=defaultdict(lambda:defaultdict(Counter));sl={};meals=[];cur=None;st=None
    for l in fh:
        m=vals.LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5;c=g[b+4] in('Client','S');p=g[10]
        if not W.search(p[:12]+' '): continue
        f=p.split(' ');t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
        try:
            if c:
                if f[0].isdigit(): f=f[1:]
                if f[0]=='u_i' and len(f)>4:
                    v=inv.get((f[3],f[4]))
                    if v in MEAL:
                        cur=[v,t,sit,lv,cls,(st[1],st[3]) if st else None,[],0];meals.append(cur)
                continue
            h=f[0]
            if h=='c_info':
                if me!=f[6]: cards={}
                me=f[6];cls=f[11]
            elif h=='lev': lv,hero=f[1],f[10]
            elif h=='equip': eq={q[0]:'.'.join(q[1:4]) for q in (x.split('.') for x in f[3:]) if len(q)>3}
            elif h=='c_mode' and f[2]==me: morph=f[3]
            elif h=='titinfo' and f[2]==me: title=f[4] if len(f)>4 else '0'
            elif h=='rest' and f[2]==me: sit=f[3]
            elif h=='bf' and f[1]=='1' and f[2]==me:
                q=f[3].split('.')
                if len(q)==3:
                    if q[2]=='0' and q[1] in cards and q[0]=='0': cards.pop(q[1])
                    else: cards[q[1]]=(t,int(q[2])/10)
            elif h=='sc':
                live=[k for k,(a,d) in cards.items() if d==0 or t-a<d-1]
                on=tuple(sorted((k for k in live if k in STAT),key=int))
                s=' '.join(f[1:25]);last=(t,s)
                by[(cls,lv,hero,' '.join('%s=%s'%z for z in sorted(eq.items(),key=lambda z:int(z[0])) if z[0]!='11'),title)][on][s]+=1
            elif h=='slinfo' and len(f)>40: sl[f[3]]=' '.join(x if len(x)<8 or '.' in x else 'B' for x in f[1:46])
            elif h=='su' and f[3]=='1' and f[4]==me: hit=t;cur=None
            elif h=='stat':
                n=[int(x) for x in f[1:5]]
                if cur and t-cur[1]>60: cur=None
                if cur and st and n[1]==st[1] and (n[0]!=st[0] or n[2]!=st[2]): cur[6].append((round(t-cur[1],1),n[0]-st[0],n[2]-st[2],'F' if n[0]==n[1] else '',sit))
                st=n
            elif h in('inv','ivn'):
                for x in f[2:]:
                    q=x.split('.')
                    if len(q)>1: inv[(f[1],q[0])]=q[1]
        except(ValueError,IndexError): continue
    proof=defaultdict(lambda:[0,0]);un=Counter();sp=[]
    for k,v in by.items():
        none=v.get((),Counter())
        for on,c in v.items():
            for s,n in c.items():
                if on and none:
                    for x in on: proof[x][0 if s in none else 1]+=n
                if re.search(r'(^| )0=',k[3]) is None or re.search(r'(^| )5=',k[3]) is None and int(k[1] or 0)<90 or re.search(r'(^| )1=',k[3]) is None: un[k+(','.join(on),s)]+=n
        ss=Counter()
        for c in v.values(): ss.update(c)
        if len(ss)>1: sp.append((k,ss.most_common(5)))
    return dict(proof),un,sp,sl,[m for m in meals if len(m[6])>1]
if __name__=='__main__':
    out=sys.argv[2];os.makedirs(out,exist_ok=True);seen=set();u=[]
    for p in sys.argv[3:]:
        for d,_,fs in os.walk(p):
            for x in fs:
                if x.lower().endswith(('.txt','.log')):
                    fn=os.path.join(d,x)
                    try:
                        with open(fn,'rb') as z: q=z.read(60000)
                    except OSError: continue
                    k=hashlib.md5(q).hexdigest()
                    if len(q)>=3000 and k not in seen: seen.add(k);u.append(fn)
    P=defaultdict(lambda:[0,0,0]);U=Counter();S=defaultdict(Counter);SL={};M=defaultdict(list)
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for r in pool.imap_unordered(work,sorted(u,key=os.path.getsize,reverse=True),1):
            if not r: continue
            for k,(a,b) in r[0].items(): P[k][0]+=a;P[k][1]+=b;P[k][2]+=1
            U.update(r[1])
            for k,L in r[2]:
                for s,n in L: S[k][s]+=n
            for k,v in r[3].items(): SL.setdefault(k,set()).add(v)
            for m in r[4]: M[m[0]].append(m)
    with open(os.path.join(out,'a.txt'),'w') as o:
        o.write('card: sheets with the card equal to one without it | different | files\n'+'\n'.join('%s: %d | %d | %d'%(k,*v) for k,v in sorted(P.items(),key=lambda z:int(z[0])))+'\n')
        o.write('\nsheets lacking slot 0, 5 or 1\n'+'\n'.join('c%s l%s h%s | %s | t%s | %s | %s *%d'%(k+(n,)) for k,n in sorted(U.items(),key=lambda z:(z[0][0] or '',int(z[0][1] or 0)))[:110])+'\n')
    with open(os.path.join(out,'b.txt'),'w') as o:
        o.write('same gear and level, several sheets\n'+'\n'.join('c%s l%s h%s | %s | t%s\n   %s'%(k+('\n   '.join('%s *%d'%x for x in c.most_common(4)),)) for k,c in sorted(S.items(),key=lambda z:-sum(z[1].values()))[:45])+'\nslinfo\n'+'\n'.join(sorted(x for v in SL.values() for x in v))+'\n')
    with open(os.path.join(out,'c.txt'),'w') as o:
        for k,L in sorted(M.items()):
            L.sort(key=lambda m:-len(m[6]));o.write('%s eaten %d\n'%(k,len(L)))
            for m in L[:4]: o.write('  c%s l%s sit%s max %s: %s\n'%(m[4],m[3],m[2],m[5],' '.join('%s:%+d/%+d%s%s'%(a,b,c,d,'s' if e=='1' else '') for a,b,c,d,e in m[6][:26])))
    for x in 'abc': print(x,os.path.getsize(os.path.join(out,x+'.txt')))
