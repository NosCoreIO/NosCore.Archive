from d import *
BN=names('BCard');S=load('Skill');M=load('monster');C={c['v']:c.get('n') for c in load('Card')}
B={}
for l in open(G+'gtd/BCard.dat',encoding='latin1'):
    p=l.rstrip('\n').split('\t')
    if len(p)>2:
        if p[1]=='VNUM':cur=int(p[2])
        elif p[1].startswith('LIST'):
            a,b=p[1][4:].split('-');B[cur,int(a),int(b)]=BN.get(p[2],p[2])
def txt(b):
    t,s,f,x=int(b[1]),int(b[2]),int(b[3]),int(b[4])
    r=B.get((t,s+1,2 if f<0 else 1),'?')
    o='%d/%d%d [%s] f=%s s=%s'%(t,s+1,2 if f<0 else 1,r[:75],f/4,x/4)
    if t==25:o+=' <%s>'%C.get(x//4)
    return o
who={}
for m in M:
    r=m.get('SKILL',[[]])[0]
    for i in range(0,len(r)-2,3):
        if r[i] not in('0','-1'):who.setdefault(int(r[i]),[]).append(m['n'])
if __name__!='x':
    pass
