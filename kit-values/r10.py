#!/usr/bin/env python3
"""Character sheet, healing items, box contents, skill lists. Read-only. Numbers only: no names, no player ids.
usage: r10.py <outdir> <folder>..."""
import sys,os,re,hashlib
from collections import Counter,defaultdict
from multiprocessing import Pool
import vals
small=lambda x: x if re.fullmatch(r'-?\d{1,5}',x) else 'B'
WANT=re.compile(r'(?:^|[ \t])(?:sc|equip|bf|lev|c_info|c_mode|stat|inv|ivn|u_i|rdi|ski|e_info|tit|rc|at|guri|slinfo|say|cancel|mlobjlst|su|qna|delay) ')
def slots(f):
    r={}
    for x in f[3:]:
        q=x.split('.')
        if len(q)>3: r[q[0]]='.'.join(q[1:4])
    return r
def work(fn):
    d=Counter();ab=Counter();heal=Counter();box=Counter();boxn=Counter();ski=Counter();ein=defaultdict(set);hs=Counter();hc=Counter()
    me=cls=lv=hero=None;eq={};morph='0';cards=set();sc=None;cause=[];inv={};st=None;use=None;sp='';hurt=0
    try: fh=open(fn,encoding='latin1')
    except OSError: return None
    for l in fh:
        m=vals.LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5;c=g[b+4] in('Client','S');p=g[10];f=p.split(' ',45)
        h=f[1] if c and f[0].isdigit() and len(f)>1 else f[0]
        if re.fullmatch(r'#?[A-Za-z_][A-Za-z_0-9]{0,14}',h): (hc if c else hs)[h]+=1
        if not WANT.search(p[:12]+' '): continue
        f=p.split(' ');t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
        try:
            if c:
                if f[0].isdigit(): f=f[1:]
                if f[0]=='u_i' and len(f)>4:
                    v=inv.get((f[3],f[4]),('?',0))
                    use=[t,v[0],f[5] if len(f)>5 else '',f[3],f[4]];boxn[v[0]]+=1
                continue
            h=f[0]
            if h=='c_info':
                if me!=f[6]: cards=set();sc=None;cause=[]
                me=f[6];cls=f[11]
            elif h=='lev':
                if lv and (lv,hero)!=(f[1],f[10]): cause.append('level')
                lv,hero=f[1],f[10]
            elif h=='equip':
                n=slots(f)
                if eq:
                    for k in sorted(set(eq)|set(n),key=int):
                        if eq.get(k)!=n.get(k): cause.append('s%s %s>%s'%(k,eq.get(k,'-'),n.get(k,'-')))
                eq=n
            elif h=='c_mode' and f[2]==me:
                if f[3]!=morph: cause.append('morph %s>%s'%(morph,f[3]))
                morph=f[3]
            elif h=='tit' : pass
            elif h=='bf' and f[1]=='1' and f[2]==me:
                q=f[3].split('.')
                if len(q)==3:
                    if q[2]=='0' and q[1] in cards and q[0]=='0': cards.discard(q[1]);cause.append('-c%s'%q[1])
                    elif q[1] not in cards: cards.add(q[1]);cause.append('+c%s l%s'%(q[1],f[4] if len(f)>4 else ''))
            elif h=='sc':
                s=tuple(int(x) for x in f[1:25])
                if sc and s!=sc:
                    x=[(i,s[i]-sc[i],sc[i]) for i in range(24) if s[i]!=sc[i]]
                    cc=list(dict.fromkeys(cause))
                    if len(cc)<=2: d[(' & '.join(cc) or 'none',cls,lv,hero,morph,' '.join('%d:%+d@%d'%y for y in x))]+=1
                elif sc and len(cause)==1: d[(cause[0],cls,lv,hero,morph,'same')]+=1
                sc=s;cause=[]
                ab[(cls,lv,hero,morph,' '.join('%s=%s'%z for z in eq.items() if z[0] not in('11',)),','.join(sorted(cards,key=int)),' '.join(map(str,s)))]+=1
            elif h=='stat':
                n=[int(x) for x in f[1:5]]
                if use and st and t-use[0]<.7 and (n[0]>st[0] or n[2]>st[2]) and n[1]==st[1]:
                    heal[(use[1],n[0]-st[0],n[2]-st[2],'full' if n[0]==n[1] else '','full' if n[2]==n[3] else '',n[1],n[3],lv)]+=1;use=None
                st=n
            elif h in('inv','ivn'):
                for x in f[2:]:
                    q=x.split('.')
                    if len(q)<2: continue
                    k=(f[1],q[0])
                    a=int(q[2]) if len(q)>2 and f[1] not in('0','6','7') and re.fullmatch(r'\d{1,5}',q[2]) else 1
                    o=inv.get(k,('?',0))
                    if h=='ivn' and use and t-use[0]<1.2 and q[1]!='-1' and (q[1]!=o[0] or a>o[1]):
                        box[(use[1],q[1],a-(o[1] if q[1]==o[0] else 0),q[2] if f[1]=='0' else '')]+=1
                    inv[k]=(q[1],a) if q[1]!='-1' else ('?',0)
            elif h=='rdi' and use: box[(use[1],'rdi '+' '.join(small(x) for x in f[1:4]),0,'')]+=1
            elif h=='ski': ski[(cls,lv,hero,morph,' '.join(re.sub(r'\|.*','',x) for x in f[1:] if x[:1].isdigit()))]+=1
            elif h=='e_info' and f[1] in('0','1','2','3','4','5'):
                q=[x for x in f if '@' not in x];ein[q[2].lstrip('-')].add(' '.join(small(x) for x in q[1:45]))
        except(ValueError,IndexError): continue
    return d,ab,heal,box,boxn,ski,dict(ein),hs,hc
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
                    k=hashlib.md5(q).hexdigest()
                    if len(q)>=3000 and k not in seen: seen.add(k);u.append(fn)
    T=[Counter() for _ in range(6)];E=defaultdict(set);HS=Counter();HC=Counter();nf=0
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for r in pool.imap_unordered(work,sorted(u,key=os.path.getsize,reverse=True),1):
            if not r: continue
            nf+=1
            for a,b in zip(T,r[:6]): a.update(b)
            for k,v in r[6].items(): E[k]|=v
            HS.update(r[7]);HC.update(r[8])
    D,A,H,B,BN,S=T
    def w(n,L):
        with open(os.path.join(out,n),'w') as o: o.write('\n'.join(L)+'\n')
        print(n,len(L),os.path.getsize(os.path.join(out,n)))
    G=defaultdict(Counter)
    for (x,c,l,he,m,df),n in D.items(): G[x][(c,l,he,m,df)]+=n
    def rows(sel,cap):
        r=[]
        for x,c in sorted(G.items(),key=lambda z:(re.sub(r'\d+','',z[0]),[int(y) for y in re.findall(r'\d+',z[0])])):
            if sel(x): r.append('%s | %s'%(x,' ; '.join('c%s l%s h%s m%s %s *%d'%(k+(n,)) for k,n in c.most_common(cap))))
        return r
    w('1_cards.txt',rows(lambda x:' & ' not in x and x[:2] in('+c','-c'),4))
    w('2_slots.txt',rows(lambda x:' & ' not in x and x[:1]=='s',3))
    w('3_other.txt',rows(lambda x:' & ' not in x and x[:1] in 'mln' ,6))
    w('4_pairs.txt',rows(lambda x:' & ' in x,2))
    w('5_abs.txt',['%s l%s h%s m%s | %s | %s | %s *%d'%(k+(n,)) for k,n in A.most_common()])
    HH=defaultdict(Counter)
    for k,n in H.items(): HH[k[0]][k[1:]]+=n
    w('6_heal.txt',['%s | %s'%(v,' ; '.join('%d%s %d%s max %d %d l%s *%d'%(k[0],k[2] and 'F',k[1],k[3] and 'F',k[4],k[5],k[6],n) for k,n in c.most_common(5))) for v,c in sorted(HH.items())])
    BB=defaultdict(Counter)
    for k,n in B.items(): BB[k[0]][k[1:]]+=n
    w('7_box.txt',['%s used %d | %s'%(v,BN[v],' '.join('%s x%d%s*%d'%(k[0],k[1],k[2] and 'r'+k[2],n) for k,n in c.most_common(40))) for v,c in sorted(BB.items())])
    w('8_ski.txt',['c%s l%s h%s m%s | %s *%d'%(k+(n,)) for k,n in sorted(S.items(),key=str)])
    w('9_einfo.txt',[x for k,v in sorted(E.items()) for x in sorted(v)])
    w('10_headers.txt',['server '+' '.join('%s:%d'%x for x in HS.most_common()),'client '+' '.join('%s:%d'%x for x in HC.most_common())])
    print(nf,'files')
if __name__=='__main__': main()
