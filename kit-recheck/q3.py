#!/usr/bin/env python3
"""Aggregated answers to the last open questions, numbers only. usage: q3.py out.txt folder..."""
import sys,os,hashlib
from collections import Counter,defaultdict
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ctx import parse
BASIC={'200','201','202','205','220','240','260','262','263'}
SUM={'416','945','2112','2113','2114','2115'}
def I(x):
    try: return int(x)
    except ValueError: return -1
def work(fn):
    C=defaultdict(Counter);me=None;mob={};pos={};hp={};cards=defaultdict(set);lv=hl=cl=0;sc=('0','0');mp='0';last={};run=0;runs='';dead=None;wear=()
    owner={};tp=[];rows=[];pend=[]
    for l in open(fn,encoding='latin1'):
        r=parse(l)
        if not r: continue
        t,c,p=r;f=p.split(' ');h=f[0]
        if c: continue
        try:
            if h=='c_info' and len(f)>11: me=f[6];cl=I(f[11])
            elif h=='at': 
                mp=f[2]
                if dead: C['revive died-on hero-level then-map'][(dead[0],hl//10*10,mp if t-dead[1]<60 else 'late')]+=1;dead=None
            elif h=='c_map' and len(f)>2: mp=f[2];own=cards[me];mob.clear();cards.clear();cards[me]=own
            elif h=='lev' and len(f)>10:
                if dead and t-dead[1]<40: C['champion exp change after a death (hero level, sign)'][(I(f[10]),(I(f[9])>dead[2])-(I(f[9])<dead[2]))]+=1
                lv=I(f[1]);hl=I(f[10]);hx=I(f[9]);work.hx=hx
            elif h=='sc' and len(f)>4: sc=(f[3],f[4])
            elif h=='equip': 
                w={x.split('.')[1] for x in f[2:] if '.' in x}; k=tuple(sorted(w&{'4389','4390','4391','4392','4437','4581','4485'}))
                if k!=wear: C['worn special gear'][k]+=1;wear=k
            elif h=='in' and f[1] in '23':
                mob[f[3]]=(f[1],f[2]);pos[f[3]]=(I(f[4]),I(f[5]));hp[f[3]]=I(f[7])
                if len(f)>10 and f[1]=='3' and f[10] not in('0','-1'): C['monster with a side (map vnum f9 f10)'][(mp,f[2],f[9],f[10])]+=1
                if len(f)>10 and f[1]=='3' and I(mp)in range(130,155): C['Glacernon monsters without side (map vnum)'][(mp,f[2])]+=f[10]=='0'
            elif h=='tp' and len(f)>4: tp.append((t,f[2],I(f[3]),I(f[4]),pos.get(f[2])));tp=tp[-20:];pos[f[2]]=(I(f[3]),I(f[4]))
            elif h=='mv' and len(f)>4: pos[f[2]]=(I(f[3]),I(f[4]))
            elif h=='st' and len(f)>4: hp[f[2]]=I(f[4]) if f[1]!='1' else I(f[4])
            elif h=='bf' and len(f)>3:
                q=f[3].split('.')
                if len(q)==3:
                    (cards[f[2]].discard if q[2]=='0' else cards[f[2]].add)(q[1])
            elif h=='die' and len(f)>4 and f[4]==me: dead=(mp,t,getattr(work,'hx',0))
            elif h=='su' and len(f)>14:
                a,b,s,d,m=f[2],f[4],f[5],I(f[13]),f[14]
                if f[1]=='1' and a==me:
                    C['skills used by the recorded player'][(s,)]+=1
                    run=run+1 if last.get('s')==s and t-last.get('t',0)<4 else 1;last={'s':s,'t':t}
                    if s in BASIC and f[3]=='3' and b in mob: rows.append((cl,lv,s,run,sc[0],sc[1],mob[b][1],m,d,'+'.join(sorted(cards[me]))or'-'))
                if s in('481','489'):
                    g=[x for x in tp if x[1]==a and t-x[0]<1]
                    dist=max(abs(g[-1][2]-g[-1][4][0]),abs(g[-1][3]-g[-1][4][1])) if g and g[-1][4] else '-'
                    C['teleport skill (skill, caster hp% band, moved, cells)'][(s,mob.get(a,('','?'))[1],hp.get(a,-1)//10*10,bool(g),dist)]+=1
                if s in('1722','1724','1727','1731'):
                    C['pinpoint (skill, by me, target kind, under 1470, under 1471)'][(s,a==me,f[3],'1470'in cards[b],'1471'in cards[b])]+=1
                    if {'1470','1471'}&cards[b]: C['pinpoint hits on pierced armour'][(s,a==me,sc if a==me else '',mob.get(b,('','player'))[1],','.join(sorted({'1470','1471'}&cards[b])),m,d)]+=1
                if s in('1138','915','872'): C['summon skill (skill, by me)'][(s,a==me)]+=1
                if a in mob and mob[a][1] in SUM: C['summon hits a player or monster (vnum, target kind)'][(mob[a][1],f[3])]+=1
                if f[1]=='1' and f[3]in'23' and b in mob and mob[b][1] in SUM: C['player hits summon'][(mob[b][1],)]+=1
        except IndexError: pass
    return {k:dict(v) for k,v in C.items()},rows
if __name__=='__main__':
    fs=[os.path.join(d,x) for p in sys.argv[2:] for d,_,n in os.walk(p) for x in n if x.lower().endswith(('.txt','.log'))]
    seen=set();u=[]
    for x in sorted(fs):
        k=hashlib.md5(open(x,'rb').read(60000)).hexdigest()
        if k not in seen: seen.add(k);u.append(x)
    T=defaultdict(Counter);R=[]
    with Pool(7) as p:
        for i,(c,r) in enumerate(p.imap_unordered(work,sorted(u,key=os.path.getsize,reverse=True))):
            for k,v in c.items(): T[k].update(v)
            R+=[(i,)+x for x in r]
    with open(sys.argv[1],'w') as o:
        for k in sorted(T):
            o.write('## %s\n'%k)
            for a,n in sorted(T[k].items(),key=lambda x:-x[1])[:400]: o.write('%s:%d\n'%(' '.join(map(str,a)),n))
        g=defaultdict(list)
        for x in R:
            if x[2]<=30 or x[3] in('220','260','200'): g[x[:4]+(min(x[4],3),)+x[5:9]+(x[10],)].append(x[9])
        o.write('## low level hits: file class level skill run-step atkmin atkmax monster hitmode cards : damages\n')
        for k,v in sorted(g.items()): 
            if len(v)>2: o.write('%s: %s\n'%(' '.join(map(str,k)),' '.join(map(str,v[:25]))))
