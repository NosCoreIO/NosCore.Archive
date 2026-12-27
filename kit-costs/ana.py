"""usage: ana.py game.json out.json [mp|skill|item|odd|all] -- prints short tables of numbers only"""
import json,sys
from collections import Counter,defaultdict
G=json.load(open(sys.argv[1]));O=json.load(open(sys.argv[2]));W=sys.argv[3] if len(sys.argv)>3 else 'all'
S,BS,BI,C=G['S'],G['BS'],G['BI'],G['C']
def z(got,n,p):
    s=(n*p*(1-p))**.5
    return (got-n*p)/s if s else (0 if got==n*p else -99 if got<n*p else 99)
def pc(b): return min(100,b[1])
if W in('mp','all'):
    c=defaultdict(Counter);F={(a,b,str(v)):n for a,b,v,n in O['F']}
    for s,a,v,l,n in O['mp']: c[(s,tuple(a))][v]+=n
    ok=no=0;print('MP skill cards | data | cost:times(files)')
    for (s,a),x in sorted(c.items(),key=lambda k:(len(k[0][1])>0,int(k[0][0]))):
        d=S.get(s,[None])[0];y=Counter({v:n for v,n in x.items() if v!='none'})
        if sum(y.values())<3: continue
        if not a and y.most_common(1)[0][0]==d and y[d]>.9*sum(y.values()): ok+=1;continue
        print(s,'class%s'%S.get(s,[0,0])[1],list(a) if a else '','|',d,'|',' '.join('%s:%d(%s)'%(v,n,F.get((s,str(list(a)) if 0 else str(tuple(a)),str(v)),'?')) for v,n in y.most_common(6)),'none:%d'%x['none'] if x['none'] else '')
    print('skills that match:',ok)
H=defaultdict(int);HL=defaultdict(Counter);L=defaultdict(int);LL=defaultdict(Counter)
for who,sk,to,vn,lv,st,c,n in O['H']:
    H[(who,sk,to,st,str(c))]+=n;HL[(who,sk,to,st,str(c))][vn]+=n
for who,sk,to,vn,lv,c,st,was,n in O['L']:
    L[(who,sk,to,c,st,was)]+=n;LL[(who,sk,to,c,st,was)][vn]+=n
if W in('skill','all'):
    rows=[];okn=0
    for (who,sk,to,st,c0),n in list(H.items()):
        if st not in('land','cast'): continue
        for b in BS.get(sk,[]):
            if b[0]!=2511 or (st=='cast')!=bool(b[4]): continue
            c=str(b[2]);on=H.get((who,sk,to,'on',c),0);free=n-on
            g=L.get((who,sk,to,c,st,0),0)+(L.get((who,sk,to,c,'ct',0),0) if st=='cast' else 0)
            r=L.get((who,sk,to,c,st,1),0)+(L.get((who,sk,to,c,'ct',1),0) if st=='cast' else 0)
            if free<25: continue
            q=z(g,free,pc(b)/100);rows.append((who,sk,to,c,b[1],g,free,r,on,q,b))
    print('\nSKILL CARDS who skill target | card(level,kind) data%% | got/hits not held, renewed/hits while held | %% z')
    for r in sorted(rows,key=lambda r:(r[0],int(r[1]))):
        who,sk,to,c,p,g,f,rn,on,q,b=r
        if abs(q)<3 or p>=100 and g>=.97*f: okn+=1;continue
        k=C.get(c,[0,0,0,0]);print(who,sk,to,'|',c,'(%d,%s,%s)'%(k[0],k[1],k[2]),p,'| %d/%d %d/%d | %.1f z%.1f'%(g,f,rn,on,100*g/f,q))
    print('within 3 sigma:',okn);print(' ; '.join('%s %s>%s %s %d%% %d/%d'%(r[0],r[1],r[2],r[3],r[4],r[5],r[6]) for r in rows if abs(r[9])<3 and r[6]>=100 and r[4]<100))
if W in('item','all'):
    I=defaultdict(int)
    for v,s,tr,to,land,lv,vn,n in O['IH']:
        if land: I[(v,s,tr)]+=n
    J=defaultdict(int)
    for v,s,tr,to,c,was,n in O['IL']: J[(v,s,tr,'self' if to=='self' else 'foe',c)]+=n
    print('\nITEM CARDS item slot | effect chance card recipient | landed hits main/second/struck | landings when hitting foe/self, when struck self/foe')
    for v,s in sorted({(v,s) for v,s,_ in I},key=lambda x:int(x[0])):
        for b in BI.get(v,[]):
            c=str(b[2])
            if c not in C or b[0]//100 not in(25,30,48,63,91,92,95,104,105,106,107,125): continue
            m=I.get((v,s,'hit0'),0),I.get((v,s,'hit1'),0),I.get((v,s,'struck'),0)
            if max(m)<100: continue
            print(v,s,'|',b[0],b[1],c,'r%d'%b[5],'| %d %d %d |'%m,*(J.get((v,s,t,w,c),0) for t,w in(('hit','foe'),('hit','self'),('struck','self'),('struck','foe'))))
if W in('odd','all'):
    print('\nCARDS THE DATA DOES NOT GIVE who skill target card : times / hits')
    x=Counter()
    for (who,sk,to,c,st,was),n in L.items():
        if any(str(b[2])==c or str(b[1])==c for b in BS.get(sk,[])): continue
        x[(who,sk,to,c)]+=n
    for (who,sk,to,c),n in x.most_common(120):
        print(who,sk,to,c,':%d/%d'%(n,H.get((who,sk,to,'cast' if to=='cast' else 'land','0'),0)),end=' ; ')
