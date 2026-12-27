"""usage: q5.py game.json out.json -- when a monster's own card lands on me: after its blow, or after mine"""
import json,sys
from collections import Counter,defaultdict
G=json.load(open(sys.argv[1]));O=json.load(open(sys.argv[2]));C,M=G['C'],G['M']
print('all: source, basic or skill, missed, tenths of a second after');c=Counter()
for card,vn,src,sk,miss,dt,lv,n in O['TM']: c[(src,'basic' if sk=='0' else sk if sk=='x' else 'skill',miss,dt)]+=n
print(' '.join('%s-%s-%d-%d:%d'%(*k,n) for k,n in sorted(c.items())))
H=defaultdict(int);T=defaultdict(int)
for vn,d,sk,miss,lv,n in O['MV']: H[(vn,d,'basic' if sk=='0' else sk,miss)]+=n;H[(vn,d,'lv')]=max(H[(vn,d,'lv')],lv)
for card,vn,src,sk,miss,dt,lv,n in O['TM']:
    if dt<=2: T[(vn,card,src,'basic' if sk=='0' else 'skill' if src=='by' else 'x',miss)]+=n
print('monster(level) card(level,kind) chance | its basic hits landed: cards, basic missed, skill hits | my hits landed: cards, my misses | highest level of mine')
for vn,l in sorted(G['BM'].items(),key=lambda x:int(x[0])):
    for b in l:
        if b[0]!=2511 or b[5]!=1: continue
        k=str(b[2]);x=[(T[(vn,k,*z)],H[(vn,*z)]) for z in(('by','basic',0),('by','basic',1),('by','skill',0),('to','x',0),('to','x',1))]
        if max(x[0][1],x[3][1])*b[1]>=300: print('%s(%s) %s(%s,%s) %d | %s | %d'%(vn,M.get(vn),k,C.get(k,[0])[0],C.get(k,[0]*3)[2],b[1],' '.join('%d/%d'%z for z in x),max(H[(vn,'by','lv')],H[(vn,'to','lv')])),end=' ; ')
print()
