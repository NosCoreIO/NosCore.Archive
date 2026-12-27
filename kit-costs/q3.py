"""usage: q3.py game.json out.json -- my skills' cards on monsters nobody else touched, against chance x (100 - resistance)"""
import json,sys
from collections import defaultdict
G=json.load(open(sys.argv[1]));O=json.load(open(sys.argv[2]));S,BS,BM,C,M,I=G['S'],G['BS'],G['BM'],G['C'],G['M'],set(G['X'])
def res(vn,card):
    k=C[card];s=0
    if int(vn) in I: return 100
    for b in BM.get(vn,[]):
        t,sub=b[0]//100,b[0]%100
        if t==45 and k[0]<=b[1]:
            kd={1:None,2:0,3:1,4:2,5:3}.get(sub//10)
            if kd is None or kd==k[2]: s+=b[2] if sub%10==2 else -b[2]
        if b[0]==2521 and b[1]==k[3] and k[0]<=b[2]: s+=80
    return min(100,max(0,s))
D=defaultdict(int)
for f,sk,vn,lv,ot,ag,c,n in O['N']: D[(f,sk,vn,lv,ot,ag,c)]+=n
R=defaultdict(lambda:[0,0,0.,0.]);Q=defaultdict(lambda:[0,0,0.]);V=defaultdict(lambda:[0,0]);FF=defaultdict(lambda:[0,0,0.])
for (f,sk,vn,lv,ot,ag,h),n in D.items():
    if h!='#': continue
    for b in BS.get(sk,[]):
        c=str(b[2])
        if b[0]!=2511 or b[4] or c not in C or C[c][1]!=2: continue
        fr=n-D.get((f,sk,vn,lv,ot,ag,'on'+c),0);g=D.get((f,sk,vn,lv,ot,ag,c),0);r=res(vn,c);p=b[1]/100*(100-r)/100
        if r==100: x=R[(sk,c,b[1],'immune',0)];x[0]+=g;x[1]+=fr;continue
        x=R[(sk,c,b[1],'alone' if not ot else 'shared',ag)];x[0]+=g;x[1]+=fr;x[2]+=p*fr;x[3]+=p*(1-p)*fr
        if not ot: x=Q[(b[1],r)];x[0]+=g;x[1]+=fr;x[2]+=p*fr;x=FF[(sk,c,f)];x[0]+=g;x[1]+=fr;x[2]+=p*fr
        if sk in('895','876'): x=V[(sk,c,vn)];x[0]+=g;x[1]+=fr
print('skill card(level,kind) chance | who touched, hit before | got/free hits, expected, z')
for (sk,c,p,w,ag),(g,n,e,v) in sorted(R.items(),key=lambda k:(int(k[0][0]),k[0][1:])):
    if n>=15: print(sk,'%s(%d,%d)'%(c,C[c][0],C[c][2]),p,w,'again' if ag else 'first','| %d/%d %.0f z%.1f'%(g,n,e,(g-e)/v**.5 if v else 0))
print('\nchance, resistance: got/n expected (alone)');print(' '.join('%d-%d:%d/%d(%.0f)'%(*k,*v) for k,v in sorted(Q.items()) if v[1]>=10))
print('\nby recording (1080 1085 895 899 923 941)');print(' '.join('%s/%s/%d:%d/%d(%.0f)'%(*k,*v) for k,v in sorted(FF.items()) if v[1]>=15 and k[0] in('1080','1085','895','899','923','941')))
print('\n895 and 876 by monster (landed ones, or 15 hits)');print(' '.join('%s/%s@%s(l%s):%d/%d'%(*k,M.get(k[2]),*v) for k,v in sorted(V.items()) if v[1]>=15 or v[0]))
