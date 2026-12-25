# Where in its streak each blow of a basic attack stands, against how much more than expected it did.
from combo import *
def main(p):
    R,E=rd(p); FX=fixed(R); pos={}; last=None
    for r in sorted((r for r in R if r['k'] in'MV'),key=lambda r:(r['f'],r['s'])):
        same=last and last[0]==r['f'] and last[1]==r['sk'] and r['hm'] not in(1,2,4,7)
        n=last[2]+1 if same else (0 if r['hm'] in(1,2,4,7) else 1)
        an=r.get('an'); rows_=combo_rows(r['sk'])
        pos[id(r)]=n; last=(r['f'],r['sk'],n)
        if rows_ and an==rows_[-1][1]: last=(r['f'],r['sk'],0)
    g=collections.defaultdict(list)
    for r in R:
        if r['k']!='M' or r['v'] in FX or r['d']<=0 or r['mo']!=0 or r['hm'] not in(0,5): continue
        o=safe(r,E,())
        if not o: continue
        _,a,z,ea,ez=o[0][0]
        if z<=5: continue
        lo,hi=[r['sc'][x+(7 if kind(skill(r['sk']),r['cl'])[1] else 0)] for x in(2,3)]
        # what the whole attack would have to be, as a percentage over the middle roll
        P=1; A=(lo+hi)/2; slope=(z-a)/max(1,hi-lo); x=(r['d']-(a+z)/2)/slope
        F=sum(b[2]//4 for b in skill(r['sk'])['bc'] if b[0]==3)+15
        g[r['cl'],r['sk'],r['an'],min(8,pos[id(r)])].append((100*x/(A+F),100*(hi-lo)/2/(A+F)))
    for k,v in sorted(g.items()):
        if len(v)>=12:
            x=sorted(y[0] for y in v); n=len(x); print(k,combo_rows(k[1]),'n',n,'half width %.0f%%'%st.median(y[1] for y in v),'attack off by',*(round(x[min(n-1,int(n*q))],1) for q in(.05,.25,.5,.75,.95)))
main(sys.argv[1])
