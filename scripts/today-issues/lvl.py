# lvl.py cmp2.csv : does less damage taken act on attack minus defence before the level difference is added
import re
s=open('mag.py').read().split("print('\\n## the other cards")[0]
s=s.split('for f in FL:')[0]
exec(s)
for f in FL:
    for h in('','510','156','1448'):
        S=[x for x in P if x['file']==f and x['mode'] in('0','5') and has(x)==h and max(q[0]+q[2] for q in parts(x))>40]
        if len(S)<30: continue
        m=SH.get(h,1); R=[]
        def g(L,x): return i(x['lvl'])-i(x['tlevel'])
        for al in [1+.02*k for k in range(-6,11)]:
            for nm,cut in(('nothing',lambda p,L:0),('attack minus defence',lambda p,L:.2*max(0,p-L)),('physical with levels',lambda p,L:.2*p),('finished hit',None)):
                n=0; ll=0
                for x in S:
                    L=g(0,x); v=[]
                    for p,c,e,q,A,D in parts(x):
                        t=p+c+e+q; v.append(m*al*(t*.8 if cut is None else t-cut(p,L)))
                    a,b=v; a=a*.99-1; b=max(5,b)*1.01+1; d=i(x['damage']); ok=a<=d<=b; n+=ok; ll+=math.log(.03/max(50,2*d)+(.97/(b-a) if ok else 0))
                R.append((ll,round(100*n/len(S)),nm,round(al,2)))
        print('## file',f,h or 'without',len(S),'median level difference',sorted(g(0,x) for x in S)[len(S)//2])
        for nm in('nothing','attack minus defence','physical with levels','finished hit'): r=max(r for r in R if r[2]==nm); print('   %-22s x%.2f fit %d%% loglik %.0f'%(nm,r[3],r[1],r[0]))
