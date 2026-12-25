# fit2.py cmp2.csv  aggregates only
import csv,collections,sys
U=[0,.1,.15,.22,.32,.43,.54,.65,.9,1.2,2,2.2,2.45,3]; ub=lambda n:U[min(13,max(0,n))]
B=[[1]*5,[1.3,1,2,1,1.5],[1.3,2,1,1.5,1],[1.3,1.5,1,1,3],[1.3,1,1.5,3,1]]
i=lambda s:int(float(s or 0))
flat=lambda l:0 if l<45 else l if l<55 else 2*l if l<60 else 3*l if l<65 else 4*l if l<70 else 5*l
L=open(sys.argv[1],encoding='utf-8-sig').read().splitlines(); L=L[next(k for k,l in enumerate(L) if l.startswith('kind,vnum')):]
C=[x for x in csv.DictReader(L) if i(x['damage'])>0 and i(x['skill'])==0]
print('plain hits',len(C),collections.Counter(x['kind'] for x in C),'level known',sum(i(x['mlv'])>0 for x in C))
def rng(x,cap=None,crit=False,lead0=False):
    lead=0 if lead0 else i(x['up'])-i(x['dup']); g=i(x['lvl'])-i(x['tlevel']); D=i(x['def']); el=i(x['elem']); o=[]
    if cap is not None: g=max(-cap,min(cap,g))
    if lead<0: D*=1+ub(-lead)
    for a in (i(x['min']),i(x['max'])):
        b=(a+g)*(1+ub(lead)); p=max(0,b-D); 
        if crit: p*=1+i(x['critr'])/100
        o.append((p,0 if not el else max(0,b+100)*i(x['erate'])/100*max(0,100-i(x['resist']))/100*B[el][min(4,i(x['telem']))]))
    f=flat(i(x['lvl']))
    lo,hi=sum(o[0]),sum(o[1]); return (1 if lo<5 else lo)+f,max(5,hi)+f,o,f
def ok(x,**k):
    a,b,_,_=rng(x,**k); return a*.97-1<=i(x['damage'])<=b*1.03+1
def q(v,p): v=sorted(v); return v[min(len(v)-1,int(len(v)*p))]
def row(n,r):
    if not r: return
    R=[(i(x['damage']))/max(1,sum(rng(x)[:2])/2) for x in r]
    print(n,'n',len(r),'fit',*['%s=%d'%(c,100*sum(ok(x,cap=c) for x in r)/len(r)) for c in(None,30,20,15,10,5,0)],'ratio',*['%.2f'%q(R,p) for p in(.1,.5,.9)])
M=[x for x in C if x['kind']=='M' and x['mode'] in('0','5') and 0<i(x['tlevel'])<=30 and not x['buffs'] and not x['mbuffs']]
print('young mates, no card on either side',len(M))
for t,f in (('all',lambda x:0),('level known / differs from its kind',lambda x:(i(x['mlv'])>0,i(x['lvl'])-i(x['lvl0']))),('gap',lambda x:(i(x['lvl'])-i(x['tlevel']))//5*5),
  ('mate level',lambda x:i(x['tlevel'])//3*3),('mate vnum',lambda x:x['tvnum']),('class of blow, element',lambda x:(x['cls'],x['elem'])),('map',lambda x:x['map']),('distance',lambda x:min(4,i(x['dist']))),
  ('upgrade lead',lambda x:i(x['up'])-i(x['dup'])),('file',lambda x:x['file'])):
    print('##',t); g=collections.defaultdict(list)
    for x in M: g[f(x)].append(x)
    for k,r in sorted(g.items(),key=lambda z:-len(z[1]))[:30]: 
        if len(r)>=8: row(k,r)
print('## worst kinds: monster kindlv reallv known mate matelv map | n | def dup up | damage quantiles | predicted lo hi')
g=collections.defaultdict(list)
for x in M: g[x['vnum'],x['lvl0'],x['lvl'],i(x['mlv'])>0,x['tvnum'],x['tlevel'],x['map']].append(x)
for k,r in sorted(g.items(),key=lambda z:-sum(not ok(x) for x in z[1]))[:60]:
    d=[i(x['damage']) for x in r]; a=[rng(x) for x in r]
    print(*k,'|',len(r),'fit %d'%(100*sum(ok(x) for x in r)/len(r)),'|',q([i(x['def']) for x in r],.5),r[0]['dup'],r[0]['up'],'cls',r[0]['cls'],'el',r[0]['elem'],r[0]['erate'],'res',r[0]['resist'],'te',r[0]['telem'],'atk',r[0]['min'],r[0]['max'],'|',*[q(d,p) for p in(0,.1,.5,.9,1)],'|',round(q([z[0] for z in a],.5)),round(q([z[1] for z in a],.5)))
# cards of type 15 on a target: which part of the blow does the percentage act on
print('## characters bearing 510')
S=[x for x in C if x['kind']=='P' and '510:' in '|'+x['buffs'] and not x['mbuffs']]
print(len(S),collections.Counter(x['buffs'] for x in S).most_common(12),collections.Counter(x['mode'] for x in S))
for cr in(False,True):
    for only in(True,False):
        T=[x for x in S if (x['mode'] in('3','6'))==cr and (x['buffs'].startswith('510:') and '|' not in x['buffs'])==only]
        T=[x for x in T if rng(x)[1]>40]
        if not T: continue
        print('crit' if cr else 'normal','510 alone' if only else 'with other cards',len(T))
        def F(f1,f2,f3,t=.01):
            c=0
            for x in T:
                _,_,o,fl=rng(x,crit=cr); a,b=[p*f1+e*f2+fl*f3 for p,e in o]; c+=a*(1-t)-1<=i(x['damage'])<=max(5,b)*(1+t)+1
            return round(100*c/len(T))
        print(' whole hit x f:',*['%.2f=%d'%(f/100,F(f/100,f/100,f/100)) for f in range(40,104,2)])
        for n,z in(('.8x.7 all',(.56,)*3),('.5 all',(.5,)*3),('.8 all',(.8,)*3),('.7 all',(.7,)*3),('phys .8, all x .7',(.56,.7,.7)),('phys .5 rest .7',(.5,.7,.7)),('none',(1,1,1))): print('  ',n,F(*z))
        rr=[i(x['damage'])/max(1,sum(rng(x,crit=cr)[:2])/2) for x in T]; print('  ratio to unreduced middle',*['%.2f'%q(rr,p) for p in(.05,.25,.5,.75,.95)])

print('## young mates again: ranged blows may be weakened by 30 % at close range')
def ok2(x):
    a,b,o,f=rng(x); d=i(x['damage']); z=[p*.7+e for p,e in o]; return ok(x) or (x['cls']=='1' and z[0]*.97-1<=d<=max(5,z[1])*1.03+1)
for n,T in (('all',M),('ranged',[x for x in M if x['cls']=='1']),('not relevelled',[x for x in M if x['lvl']==x['lvl0']]),('no elemental',[x for x in M if x['elem']=='0'])): print(n,len(T),'%d'%(100*sum(map(ok2,T))/max(1,len(T))))
for x in M:
    if not ok2(x): print(*(x[k] for k in('file','map','vnum','lvl0','lvl','mlv','tvnum','tlevel','cls','elem','telem','up','dup','def','min','max','mode','damage','dist')),[round(v) for v in rng(x)[:2]])
