from base import *
WB={1:'c',2:'d'}  # helper
def bl(v,lv):  # effect value decode: value/4, flag bits in low 2 (1 level scaled)
    raw=v//4 if v>=0 else -((-v)//4); k=v&3
    return raw*lv if k==1 else (lv//raw if k==2 and raw else raw)
def item_bc(v):
    it=IT.get(abs(v)); 
    if not it: return []
    b=list(map(int,it['BUFF'][2:])); return [(b[i],b[i+3],b[i+1],b[i+2]) for i in range(0,len(b)-4,5) if b[i]>0]
def card_bc(c):
    cd=CD.get(int(c)); o=[]
    if not cd: return o
    for k in('1ST','2ST'):
        b=list(map(int,cd[k][2:]))
        for i in range(0,len(b)-5,6):
            if b[i]>0: o.append((b[i],b[i+1],b[i+4],b[i+5]))
    return o
def worn(eq): return [tuple(int(x) for x in p.split('.')[:4]) for p in eq.split() if p.count('.')>=3]
CLS_CAP=None
def effects(r):
    lv=r['lv']; o=[]
    for s,v,ra,up in worn(r['eq']): o+=[(t,st,bl(f,lv),bl(x,lv),'i%d'%v) for t,st,f,x in item_bc(v)]
    for p in filter(None,r['b'].split('|')):
        c,l=p.split(':'); o+=[(t,st,bl(f,int(l) if l.isdigit() and int(l)>0 else lv),bl(x,lv),'c'+c) for t,st,f,x in card_bc(c)]
    return o
RAR={-2:.6,-1:.8,0:1,1:1.1,2:1.2,3:1.3,4:1.5,5:1.7,6:1.8,7:2.0,8:2.3}
def kind(sk,cl):
    ty=sk['t'][3]; sec=sk['t'][4]==1
    if ty==1: k=1
    elif ty==2: k=2
    elif ty in(3,5): k=(0 if sec else 1) if cl==2 else 1 if sec else 2 if cl==3 else 0
    else: k=0
    return k,sec
def elrate(l): return min(l,50)+2*max(0,l-50)+2*sum(l>=x for x in(1,30,60,90,100,110,120))
def weapon(E,eq,sec):
    for s,v,ra,up in worn(eq):
        if s==(5 if sec else 0):
            for t in('0','1','5'):
                e=E.get(f'{t} {abs(v)} {ra} {up}')
                if e: f=e[0].split(); return up,int(f[6]),int(f[7])
            return up,None,None
    return 0,0,0
def predict(r,E,extra=None):
    sk=skill(r['sk']); m=MON.get(r['v'])
    if not sk or not m: return None
    k,sec=kind(sk,r['cl']); sc=r['sc']; o=7 if sec else 0
    up,lo,hi=sc[o+1],sc[o+2],sc[o+3]; cr=sc[o+6]
    ef=effects(r); se=[(t,s,bl(f,r['lv']),bl(x,r['lv']),'s') for t,s,f,x,_ in sk['bc']]
    cards=[e for e in ef if e[4][0]=='c']
    S=lambda L,t,s:sum(e[2] for e in L if e[0]==t and e[1]==s)
    crit=r['hm'] in(3,6)
    up+=S(cards,3,4); w=weapon(E,r['eq'],sec)
    D,Da=[(m['c'],m['ac']),(m['d'],m['ad']),(m['g'],m['ag'])][k]
    lead=max(0,up)-m['up']; b=UB[min(13,abs(lead))]
    unk=False
    wl=wh=0
    if lead<0: D+=int(Da*b)
    elif lead>0:
        if w[1] is None: unk=True
        else: wl,wh=w[1],w[2]
    flat=15+S(se,3,0)+S(se,3,k+1)+S(cards,3,0)+S(cards,3,k+1)
    cl=lo
    if crit: cl=lo+(wh-wl)//2 if wh else (lo+hi)//2
    Al=cl+flat+int((((wl+wh)//2) if crit else wl)*b if lead>0 else 0); Ah=hi+flat+int(wh*b if lead>0 else 0)
    L=r['lv']-(r['ml'][0] if r['ml'][0]>0 else m['lv'])+S(ef,18,0)
    el=sk['t'][5]; fe,fr=r['fa']; el_on = (el==fe and fe) or (el==0 and r['mo']==0 and fe)
    res=[0,m['f'],m['w'],m['l'],m['k']][fe] if fe<5 else 0
    res+=S(ef,14,0)+S(ef,14,fe)+S(se,14,0)+S(se,14,fe)
    rate=fr; slk=True
    if r['mo'] and el:
        s=r['sl'].split('|')
        if len(s)==2 and s[0].split()[0:1] and IT.get(int(s[0].split()[0])) and int(IT[int(s[0].split()[0])]['INDEX'][6 if False else 6])!=-9 :
            q=s[1].split(); 
            if len(q)>14: rate+=elrate(int(q[1])+int(q[9]))+int(q[14])
            else: slk=False
            slk=slk and int(s[0].split()[1])==r['mo']
        else: slk=False
    if extra is not None and r['mo'] and el: rate=fr+extra; slk=True
    if el==0: rate=0
    F=S(ef,7,4)+S(ef,7,fe-1)+S(se,7,4)+S(se,7,fe-1)
    P=100+S(ef,44,1)+S(ef,4,4)
    near=k==1 and 0<=r['ds']<=1 and not any(e[0]==16 and e[1]==2 for e in ef+se)
    cb=cr+S(cards,5,1)+S(se,5,1)
    def fin(A):
        d=A-D
        if near: d=d*.7
        E_=max(0,((A+100)*rate/100+F)*(100-res)/100*B[fe][min(4,m['el'])]) if el_on else 0
        phys=d
        if crit: phys+=max(0,d)*cb/100
        t=(max(0,phys+L)+E_)*P/100
        return max(1,t-ld(m['lv'])),E_
    (a,ea),(z,ez)=fin(Al),fin(Ah)
    P100=P/100*(0 if not el_on else (100-res)/100*B[fe][min(4,m['el'])])/100
    return dict(sl_lo=(Al+100)*P100,sl_hi=(Ah+100)*P100,fe=fe,m=m,lo=a,hi=z,el=ea,k=k,sec=sec,lead=lead,unk=unk,slk=slk,crit=crit,el_on=bool(el_on),near=near,ef=ef,se=se,L=L,D=D,Al=Al,Ah=Ah,F=F,rate=rate,res=res,P=P)
