from job import *
def streaks(R):
    # position of each use in its streak of the same skill
    last={}; pos={}
    for r in sorted((r for r in R if r['k'] in'MV'),key=lambda r:(r['f'],r['s'])):
        f=r['f']; p=last.get(f)
        n=p[1]+1 if p and p[0]==r['sk'] else 1
        last[f]=(r['sk'],n); pos[id(r)]=n
    return pos
if __name__=='__main__':
    R,E,X,F,g=load_(sys.argv[1]); P=streaks(R)
    rows=lambda sk:[(int(c[i]),int(c[i+1])) for c in [SK[sk].get('FCOMBO',['']*3+['0']*9)[3:]] for i in(0,3,6) if int(c[i])]
    G=[q for q in X if not q['unk'] and (q['slk'] or not q['el_on']) and not q['crit'] and q['gs']>.3]
    sk=collections.Counter(q['r']['sk'] for q in G if rows(q['r']['sk']))
    for s,n in sk.most_common(12):
        m=max(a for a,_ in rows(s)); print('skill',s,rows(s))
        by('streak position',lambda q:((P[id(q['r'])]-1)%m)+1,[q for q in G if q['r']['sk']==s],8)
