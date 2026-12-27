import re
G='/home/user/gd/'
def names(f):
    d={}
    for l in open(G+'uk/_code_uk_%s.txt'%f,encoding='latin1'):
        p=l.rstrip('\n').split('\t')
        if len(p)>1:d[p[0]]=p[1]
    return d
def load(f):
    N=names(f);out=[];cur=None
    for l in open(G+'gtd/%s.dat'%f,encoding='latin1'):
        p=l.rstrip('\n').split('\t')
        if len(p)<2 or l.startswith('#'):continue
        k=p[1]
        if k=='VNUM':
            cur={'VNUM':[p[2:]]};out.append(cur);continue
        if cur is None:continue
        if k=='NAME':cur['n']=N.get(p[2],p[2])
        cur.setdefault(k,[]).append(p[2:])
    for c in out:c['v']=int(c['VNUM'][0][0])
    return out
