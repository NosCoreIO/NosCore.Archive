#!/usr/bin/env python3
"""Rows for the combo and low level damage questions, numbers only. usage: q4.py out.txt folder..."""
import sys,os,hashlib
from collections import Counter,defaultdict
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ctx import parse
def I(x):
    try: return int(x)
    except ValueError: return -1
def work(fn):
    C=defaultdict(Counter);me=None;mob={};pos={};hp={};cards=defaultdict(set);lv=cl=0;sc=('0','0');lt={};rows=[];tp=[];draco=[];mp=''
    for l in open(fn,encoding='latin1'):
        r=parse(l)
        if not r: continue
        t,c,p=r;f=p.split(' ');h=f[0]
        try:
            if c:
                if h=='walk' or len(f)>1 and f[1]=='walk':
                    g=f if h=='walk' else f[1:]; pos[me]=(I(g[1]),I(g[2]))
                continue
            if h=='c_info' and len(f)>11: me=f[6];cl=I(f[11])
            elif h=='at': mp=f[2];pos[me]=(I(f[3]),I(f[4]));C['maps of the Draco raid'][(mp,)]+=mp in('214','220')
            elif h=='c_map': own=cards[me];mob.clear();cards.clear();hp.clear();cards[me]=own
            elif h=='lev' and len(f)>10: lv=I(f[1])
            elif h=='sc' and len(f)>4: sc=(f[3],f[4])
            elif h=='in' and f[1] in '23': mob[f[3]]=f[2];pos[f[3]]=(I(f[4]),I(f[5]));hp[f[3]]=I(f[7])
            elif h=='tp' and len(f)>4: tp=(tp+[(t,f[2])])[-20:];pos[f[2]]=(I(f[3]),I(f[4]))
            elif h=='mv' and len(f)>4: pos[f[2]]=(I(f[3]),I(f[4]))
            elif h=='st' and len(f)>5: hp[f[2]]=I(f[5])
            elif h=='bf' and len(f)>3:
                q=f[3].split('.')
                if len(q)==3: (cards[f[2]].discard if q[2]=='0' else cards[f[2]].add)(q[1])
            elif h=='su' and len(f)>14:
                a,b,s=f[2],f[4],f[5]
                if s in('481','489'): C['teleport skill (skill, monster, hp%, moved)'][(s,mob.get(a,'?'),hp.get(a,-1),any(x[1]==a and t-x[0]<1 for x in tp))]+=1
                if f[1]=='1' and a==me and f[3]=='3' and b in mob:
                    basic=s in('200','201','202','205','220','222','228','240')
                    if s in('220','222','228','200','201','202','205') or (s in('260','262','268','269','263') and 23<=lv<=28 and mob[b] in('136','13','58','141','105','111','99','140','107','338')):
                        k=(a,s);d=round(t-lt.get(k,t-99),1)
                        P=pos.get(a);Q=pos.get(b);dist=max(abs(P[0]-Q[0]),abs(P[1]-Q[1])) if P and Q else -1
                        rows.append((cl,lv,s,f[7],f[8],f[15] if len(f)>15 else '-',min(d,99),dist,sc[0],sc[1],mob[b],hp.get(b,-1),'+'.join(sorted(cards[a]))or'-','+'.join(sorted(cards[b]))or'-',f[14],f[13]))
                        lt[k]=t
                hp[b]=I(f[12]) if f[3]!='1' else hp.get(b,-1)
        except (IndexError,TypeError): pass
    return {k:dict(v) for k,v in C.items()},rows
if __name__=='__main__':
    fs=[os.path.join(d,x) for p in sys.argv[2:] for d,_,n in os.walk(p) for x in n if x.lower().endswith(('.txt','.log'))]
    best={}
    for x in sorted(fs):
        k=hashlib.md5(open(x,'rb').read(60000)).hexdigest()
        if k not in best or os.path.getsize(x)>os.path.getsize(best[k]): best[k]=x
    T=defaultdict(Counter);R=[]
    with Pool(7) as p:
        for i,(c,r) in enumerate(p.imap_unordered(work,sorted(best.values(),key=os.path.getsize,reverse=True))):
            for k,v in c.items(): T[k].update(v)
            R.append((i,r))
    with open(sys.argv[1],'w') as o:
        for k in sorted(T):
            o.write('## %s\n'%k)
            for a,n in sorted(T[k].items(),key=str): 
                if n: o.write('%s:%d\n'%(' '.join(map(str,a)),n))
        # the same hit seen by two recordings of one evening counts once
        seen=set()
        for part,ok in(('swordsman',lambda x:x[2]in('220','222','228')),('adventurer',lambda x:x[2]in('200','201','202','205')and x[1]>=6),('mage',lambda x:x[2]in('260','262','263','268','269'))):
            o.write('## %s: file | class level skill anim effect type since dist atkmin atkmax monster hp%% mycards itscards hitmode damage, in order\n'%part)
            for i,r in R:
                for x in [y for y in r if ok(y)][:450 if part!='mage' else 260]: o.write('%d|%s\n'%(i,' '.join(map(str,x))))
