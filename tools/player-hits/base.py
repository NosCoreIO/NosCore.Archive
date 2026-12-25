import sys,json,gzip,csv,collections,statistics as st
import os; W=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,W); import get
from dat import load

MON={}
for r in csv.reader(gzip.open(W+'mon.csv.gz','rt')):
    r=list(map(int,r)); MON[r[0]]=dict(zip('v lv race rt c d g dodge ac ad ag up el f w l k hp'.split(),r))
SK=load(W+'dat/Skill.dat'); IT=load(W+'dat/Item.dat'); CD=load(W+'dat/Card.dat')
UB=[0.0,0.1,0.15,0.22,0.32,0.43,0.54,0.65,0.9,1.2,2.0,2.2,2.45,3.0]
B=[[1,1,1,1,1],[1.3,1,2,1,1.5],[1.3,2,1,1.5,1],[1.3,1.5,1,1,3],[1.3,1,1.5,3,1]]
def ld(l): return 0 if l<45 else l if l<55 else l*2 if l<60 else l*3 if l<65 else l*4 if l<70 else l*5
def rd(p):
    R=[json.loads(l) for l in gzip.open(p,'rt')]; T=R.pop(); tab=[json.loads(x) for x in T['tab']]
    for r in R:
        for c in('sc','eq','sl','b','mb','ob','ms'): r[c]=tab[r[c]]
    return R,T['einfo']
def skill(v):
    s=SK.get(v); 
    if not s: return None
    t=s['TYPE']; bc=[]
    for a in s['*']:
        if a[1]=='BASIC': 
            x=list(map(int,a[2:])); 
            if x[1]: bc.append((x[1],x[2],x[3],x[4],x[5] if len(x)>5 else 0))
    return dict(t=list(map(int,t[2:])),bc=bc,tg=s['TARGET'])
