#!/usr/bin/env python3
"""What each combo blow of a basic attack adds to the attack, numbers only. usage: q6.py out.txt folder..."""
import sys,os,hashlib,math
from collections import defaultdict
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ctx import parse
S={'200','220','240','260','811','822','833','844','900','911','922','944','1056','1089','1168','1291','1338','1357','1525','1577','2004'}
def work(fn):
    G=defaultdict(list);me=None;mob={};cards=defaultdict(set);lv=0;sc=('0','0');cl='0'
    for l in open(fn,encoding='latin1'):
        r=parse(l)
        if not r or r[1]: continue
        f=r[2].split(' ');h=f[0]
        try:
            if h=='c_info': me=f[6];cl=f[11]
            elif h=='c_map': own=cards[me];mob.clear();cards.clear();cards[me]=own
            elif h=='lev': lv=f[1]
            elif h=='sc': sc=(f[3],f[4])
            elif h=='in' and f[1]=='3': mob[f[3]]=f[2];cards[f[3]]=set()
            elif h=='bf':
                q=f[3].split('.')
                if len(q)==3: (cards[f[2]].discard if q[2]=='0' else cards[f[2]].add)(q[1])
            elif h=='su' and f[1]=='1' and f[2]==me and f[3]=='3' and f[5] in S and f[4] in mob and f[14] in('0','3','5'):
                G[(f[5],f[14],cl,lv,sc,mob[f[4]],tuple(sorted(cards[me])),tuple(sorted(cards[f[4]])))].append((f[7]+'/'+f[8],int(f[13])))
        except (IndexError,ValueError): pass
    return dict(G)
if __name__=='__main__':
    fs=[os.path.join(d,x) for p in sys.argv[2:] for d,_,n in os.walk(p) for x in n if x.lower().endswith(('.txt','.log'))]
    best={}
    for x in sorted(fs):
        k=hashlib.md5(open(x,'rb').read(60000)).hexdigest()
        if k not in best or os.path.getsize(x)>os.path.getsize(best[k]): best[k]=x
    A=defaultdict(list)   # (skill, hitmode, anim) -> (diff in % of the attack, weight)
    with Pool(7) as p:
        for i,g in enumerate(p.imap_unordered(work,list(best.values()))):
            for k,v in g.items():
                B=defaultdict(list)
                for a,d in v: B[a].append(d)
                base=max((a for a in B if a.startswith('11/') or a.startswith('14/')),key=lambda a:len(B[a]),default=None)
                if base is None or len(B[base])<3: continue
                b=B[base];mb=sum(b)/len(b);vb=sum((x-mb)**2 for x in b)/(len(b)-1);
                if vb==0: continue   # a skill that always does the same damage
                atk=(int(k[4][0])+int(k[4][1]))/2+15
                for a,x in B.items():
                    if a==base: continue
                    m=sum(x)/len(x);var=max(vb,1)*(1/len(b)+1/len(x));A[(k[0],k[1],base,a)].append((100*(m-mb)/atk,(atk/100)**2/var,len(x),m/mb,k[5],k[3]))
    with open(sys.argv[1],'w') as o:
        o.write('## skill hitmode first-blow anim | groups blows | mean %% of the attack +- error | mean ratio of damage\n')
        for k,v in sorted(A.items()):
            w=sum(x[1] for x in v);n=sum(x[2] for x in v)
            o.write('%s | %d %d | %.1f +- %.1f | %.3f\n'%(' '.join(k),len(v),n,sum(x[0]*x[1] for x in v)/w,w**-.5,sum(x[3]*x[2] for x in v)/n))
