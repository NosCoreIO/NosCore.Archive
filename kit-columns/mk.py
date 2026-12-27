from b import *
import json
from collections import defaultdict
T={}
for s in S:
    r=[[int(b[4])//4,int(b[3])/4,int(b[5])] for b in s.get('BASIC',[]) if b[1]=='25' and b[2]=='0' and int(b[3])>0]
    if r:T[s['v']]=r
CO=set()
for c in load('Card'):
    for sec,n in(('1ST',3),('2ST',2)):
        r=c.get(sec,[[]])[0]
        for i in range(n):
            b=r[6*i:6*i+6]
            if len(b)==6 and (b[0],b[1]) in(('17','3'),('81','2'),('88','4'),('86','0')):CO.add(c['v'])
cd={s['v']:int(s['DATA'][0][5]) for s in S}
odd={s['v']:[int(s['EFFECT'][0][6]),int(s['EFFECT'][0][7]),int(s['DATA'][0][2]),int(s['DATA'][0][6]),int(s['DATA'][0][7]),int(s['DATA'][0][9]),int(s['DATA'][0][13]),int(s['DATA'][0][14])] for s in S if s['TYPE'][0][0] in '145'}
json.dump({'T':T,'CO':sorted(CO),'cd':cd},open('/home/user/w/kit/game.json','w'),separators=(',',':'))
json.dump(odd,open('/home/user/w/odd.json','w'))
