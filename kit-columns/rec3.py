#!/usr/bin/env python3
"""How often a monster's card lands on the recording's player, by level difference and by the last column of its line.
Reads recordings only, writes nothing, prints counts.  usage: rec3.py <g3.json> <folder>..."""
import sys,re,os,hashlib,json
from collections import Counter,defaultdict
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(?:Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t(?:R)\s*\tW\s*\t)((?:c_info|at|lev|in|out|die|su|bf) .+)$')
G=json.load(open(sys.argv[1]));SK=G['S'];OW=G['O'];LV=G['LV']
MISS={'1','4','7','2','-2'}
def work(fn):
    Z=Counter();rows=0;me=None;lvl=0;day=0;lt=None;vn={};mine={};hits={}
    for l in open(fn,encoding='latin1'):
        m=LINE.match(l.rstrip('\r\n '))
        if not m: continue
        try:
            g=m.groups();b=0 if g[0] else 4
            t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
            if lt is not None and lt-t>43200: day+=86400
            lt=t;t+=day;f=g[8].split(' ');h=f[0];n=len(f);rows+=1
            if h=='c_info' and n>6 and f[6].isdigit(): me=f[6]
            elif h=='at' and n>4: me=f[1];vn.clear();hits.clear()
            elif h=='lev' and n>1 and f[1].isdigit(): lvl=int(f[1])
            elif h=='in' and n>6 and f[1]=='3': vn[f[3]]=f[2]
            elif h=='su' and n>14 and f[1]=='3' and f[3]=='1' and f[4]==me and lvl:
                v=vn.get(f[2]);
                if v is None: continue
                land=f[11]=='1' and f[14] not in MISS
                d=(lvl-LV.get(v,lvl))//10*10;d=max(-30,min(60,d));band=lvl//20*20
                L=[(str(c),ch,w,'skill',v,f[5]) for c,ch,w in SK.get(f[5],[])]+[(str(c),ch,w,'own',v,'0') for c,ch,w,s in OW.get(v,[]) if w!=2]
                pend=[]
                for x in L:
                    if x[0] in mine and mine[x[0]]>t or not land: continue
                    Z[(x[3],x[2],band,d,'e')]+=x[1]/100;Z[(x[3],x[2],band,d,'h')]+=1
                    Z[('m',)+x+('h',)]+=1;pend.append((x,band,d))
                hits[f[2]]=(t,pend)
            elif h=='bf' and n>3 and f[1]=='1' and f[2]==me:
                q=f[3].split('.')
                if len(q)!=3: continue
                d0=int(q[2]);c=q[1]
                if d0==0: mine.pop(c,None);continue
                was=c in mine and mine[c]>t;mine[c]=t+(d0/10 if d0>0 else 1e6)
                if was: continue
                best=None
                for a,(u,p) in hits.items():
                    if t-u<.35:
                        for x in p:
                            if x[0][0]==c and (best is None or u>best[0]): best=(u,x)
                if best:
                    x,band,d=best[1];Z[(x[3],x[2],band,d,'l')]+=1;Z[('m',)+x+('l',)]+=1
        except(ValueError,IndexError): continue
    return rows,Z
def main():
    seen=set();u=[]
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
    u.sort(key=os.path.getsize,reverse=True);Z=Counter();nf=nr=0
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for r,z in pool.imap_unordered(work,u,1):
            if r<50: continue
            nf+=1;nr+=r;Z.update(z)
    print(nf,'files',nr,'lines')
    print('card of | last column | my level from | my level minus the monster\'s, from | landed hits, expected cards, cards')
    for k in sorted({k[:4] for k in Z if k[0]!='m'}): print(*k,'|',Z[k+('h',)],round(Z[k+('e',)],1),Z[k+('l',)])
    print('monster(level) skill card chance column | landed hits, expected, cards  (most expected first)')
    ks=sorted({k[:7] for k in Z if k[0]=='m'},key=lambda k:-Z[k+('h',)]*k[2])
    for k in ks[:70]: _,c,ch,w,s,v,q=k;print(f'{v}({LV.get(v)})',q if s=='skill' else 'own',c,ch,w,'|',Z[k+('h',)],round(Z[k+('h',)]*ch/100,1),Z[k+('l',)])
if __name__=='__main__': main()
