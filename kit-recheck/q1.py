import sys,os,re
from collections import defaultdict,Counter
d=sys.argv[1]
def rd(n): 
    for l in open(os.path.join(d,n+'.tsv'),encoding='utf-8'):
        p=l.rstrip('\n').split('\t');yield p[:-2],int(p[-2]),int(p[-1])
def key(x): return (0,int(x)) if re.fullmatch(r'-?\d+',x) else (1,x)
B={'me':'m','player':'p','npc/mate':'n','monster':'o'}
c=defaultdict(Counter)
for a,n,f in rd('cards'): c[a[0]][B.get(a[1],a[1])]+=n
print('## cards card:bearer count');print(' '.join('%s:%s'%(k,''.join('%s%d'%x for x in sorted(c[k].items()))) for k in sorted(c,key=key)))
c=defaultdict(Counter)
for a,n,f in rd('skills'):
    s,t=a[1].split('>');c[a[0]][B.get(s,s)]+=n
print('## skills vnum:caster count');print(' '.join('%s:%s'%(k,''.join('%s%d'%x for x in sorted(c[k].items()))) for k in sorted(c,key=key)))
c=defaultdict(Counter)
for a,n,f in rd('i18n'):
    if a[0] in('qnai','qnai2','dlgi','dlgi2'): c['Q '+a[0]+' '+a[2]][a[1]]+=n
    else: c[a[2]][a[0].replace('2','')+a[1]]+=n
print('## i18n id:count');print(' '.join('%s:%d'%(k,sum(c[k].values())) for k in sorted(c,key=key) if k[0]!='Q'));print('\n'.join('%s:%d'%(k,sum(c[k].values())) for k in sorted(c) if k[0]=='Q'))
c=Counter()
for a,n,f in rd('use'):
    if a[1]=='#': c[a[0].lstrip('-')]+=n
print('## used items vnum:count');print(' '.join('%s:%d'%(k,c[k]) for k in sorted(c,key=key)))
c=Counter();lim=Counter();r=defaultdict(Counter)
for a,n,f in rd('items'):
    q=a[0].split(' r');v=q[0];c[v.lstrip('L')]+=n
    if v[0]=='L': lim[v[1:]]+=n
print('## items seen vnum');print(' '.join(sorted(c,key=key)));print('## limited');print(' '.join(sorted(lim,key=key)))
print('## maps map:files');print(' '.join('%s:%d'%(a[0],f) for a,n,f in rd('maps')))
print('## ts');print('\n'.join('%s %d/%d'%(a[0],n,f) for a,n,f in rd('ts')))
print('## nrun');print('\n'.join('%s %d/%d'%(a[0],n,f) for a,n,f in rd('nrun') if re.match(r'(n_run|guri|qt|sl|ps_op|bp|mled|up_gr)',a[0])))
print('## die');print(' '.join('%s:%d'%(a[0],n) for a,n,f in rd('die')))
print('## partner gear and other info')
for a,n,f in rd('info'):
    x=a[1].split(' ')
    if len(x)<2: continue
    v=x[1].lstrip('-')
    if v.isdigit() and (990<=int(v)<=997 or 4777<=int(v)<=4794) or x[0]=='9' : print(a[0],a[1][:260],n)
c=Counter()
for a,n,f in rd('info'): c[a[0]+' '+a[1].split(' ')[0]]+=1
print('## info kinds',dict(c))
