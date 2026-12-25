import re
def load(p):
    r={};cur=None
    for l in open(p,encoding='latin1'):
        a=('\t'+l.strip()).split('\t')
        if len(a)<3: 
            continue
        if a[1]=='VNUM': cur={};r[int(a[2])]=cur
        if cur is not None: cur.setdefault(a[1],a); cur.setdefault('*',[]).append(a)
    return r
