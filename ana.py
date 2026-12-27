"""tables from num.py's output. usage: ana.py <num outdir> <game.json> <report prefix>"""
import json,sys
from collections import defaultdict,Counter
d,G,P=sys.argv[1],json.load(open(sys.argv[2])),sys.argv[3]
S,M,C,BC,BS=[{int(k):v for k,v in G[x].items()} for x in('S','M','C','BC','BS')]
def within(a,b,r): return a<=r and b<=r and a+b<=2*((2*r+1)//3)+1
o=open(P+'_area.txt','w');R=defaultdict(lambda:[0,0,0,0]);H=defaultdict(lambda:[0,0]);seen=defaultdict(lambda:[0,0])
for l in open(d+'/area.tsv'):
    sk,an,vn,a,b,hit,n=[int(x) if x.lstrip('-').isdigit() else x for x in l.split()]
    s=S.get(sk)
    if not s or s[1]==0 and s[3]==0 or an!=('target' if s[0]==0 else 'caster'): continue
    sz=M.get(vn,[0])[0];p=within(a,b,s[3]+sz);x=R[sk];x[(0 if p else 1) if hit else (2 if p else 3)]+=n
    if not s[4]: H[(s[0],s[3],min(sz,3),a,b)][1-hit]+=n
o.write('skill ttype hit range area cells class cast | hit&in hit&out miss&in miss&out\n')
for k,x in sorted(R.items(),key=lambda z:-sum(z[1][:3])):
    if sum(x[:2])>=8: o.write('%d %s | %d %d %d %d\n'%(k,' '.join(map(str,S[k][:5]+S[k][6:])),*x))
o.write('\nshape: ttype area size : (max,min) hit/total ...\n');g=defaultdict(dict)
for (tt,r,sz,a,b),(h,m) in H.items(): g[(tt,r,sz)][(a,b)]=(h,h+m)
for k in sorted(g):
    if sum(v[0] for v in g[k].values())<60: continue
    o.write('%s\n'%(k,))
    for a in range(0,k[1]+k[2]+4):
        o.write('  %d: '%a+' '.join('%d/%d'%g[k].get((a,b),(0,0)) for b in range(0,a+1))+'\n')
o.close()
GAIN={(22,11):'f',(23,31):'f',(37,11):'p'};LOSS={(22,12):'f',(23,32):'f',(37,12):'p'};OTHER={(23,11),(23,12),(37,41),(37,42),(51,21),(50,51)}
def pred(b,lv,mx):
    v=b[2]
    if b[5]: v=max(1,lv//max(1,v)) if b[6] else v*max(1,lv)
    t=(GAIN.get((b[0],b[1])) or LOSS.get((b[0],b[1])))
    return v if t=='f' else mx*v//100
rows=[json.loads(l) for l in open(d+'/vit.jsonl')]
card=defaultdict(lambda:[0,0,0,0,[],Counter()]);skill=defaultdict(lambda:[0,0,Counter()]);free=defaultdict(Counter)
for f,h,who,vn,tl,mx,hp,amt,sk,act,mp,use,lvl in rows:
    T=GAIN if h=='rc' else LOSS
    cs=[(i,e,lv,[b for b in BC.get(i,[]) if b[4]>0 and (b[0],b[1]) in T]) for i,e,lv in act];cs=[x for x in cs if x[3]]
    odd=[i for i,e,lv in act if any((b[0],b[1]) in OTHER for b in BC.get(i,[]))]
    ps=[sum(pred(b,lv,mx) for b in L) for i,e,lv,L in cs]
    sums={0}
    for p in ps: sums|={x+p for x in sums}
    if cs:
        ok=any(abs(amt-x)<=1 for x in sums if x) or h=='rc' and mx and hp>=mx-1
        for (i,e,lv,L),p in zip(cs,ps):
            z=card[(i,h,who)];z[0]+=1;z[1]+=abs(amt-p)<=1;z[2]+=ok
            if not sk and abs(amt-p)<=1: z[5][round(e%2,1)]+=1
            if e<2 and abs(amt-p)<=1 and not sk: z[3]+=1
            if not ok and not sk and len(z[4])<7: z[4].append((amt,p,lv,mx,hp,e,[a[0] for a in act],odd))
        if ok: continue
    if sk:
        z=skill[(sk[0],h,sk[1],sk[2],who)];z[0]+=1;z[2][(amt,tl or lvl if who=='me' or sk[2]=='me' else 0,mx)]+=1
    elif not cs: free[(h,who,tuple(a[0] for a in act) if len(act)<4 else ('many',),mp if h=='dm' else 0,use)][(amt,vn if who!='me' else 0,tl,mx)]+=1
o=open(P+'_vit.txt','w')
o.write('card kind who lines | n single ok first<2s | unexplained samples | phase\n')
for k,z in sorted(card.items(),key=lambda x:-x[1][0]):
    if z[0]<4: continue
    o.write('%s %s | %d %d %d %d | %s | %s\n'%(k,[b[:7] for b in BC[k[0]] if (b[0],b[1]) in GAIN or (b[0],b[1]) in LOSS],*z[:4],z[4] if z[2]<z[0]*.9 else '',dict(z[5].most_common(4))))
o.write('\nskill kind dir caster target | n | skill lines | samples (amt, level, maxhp)\n')
K={x for x in list(GAIN)+list(LOSS)+list(OTHER)}
for k,z in sorted(skill.items(),key=lambda x:-x[1][0]):
    if z[0]<3: continue
    o.write('%s | %d | %s | %s\n'%(k,z[0],[b[:10] for b in BS.get(int(k[0]),[])][:8],z[2].most_common(7)))
o.write('\nfree: kind who cards map item | samples (amt, vnum, level, maxhp)\n')
for k,z in sorted(free.items(),key=lambda x:-sum(x[1].values()))[:160]:
    o.write('%s | %d | %s\n'%(k,sum(z.values()),z.most_common(5)))
o.close()
o=open(P+'_misc.txt','w')
o.write(open(d+'/DC.tsv').read()+'\n');sp=Counter()
for l in open(d+'/SP.tsv'):
    a=l.split();sp[tuple(a[:4])]+=int(a[-1])
o.write('sp: daily extra blows kills\n'+' ; '.join('%s=%d'%(' '.join(k),v) for k,v in sp.most_common(60))+'\n')
D=defaultdict(list)
for l in open(d+'/drops.jsonl'):
    v,w,t,n,mp=json.loads(l);D[('gold' if v=='1046' else 'item',w,mp)].append(t)
for k,v in sorted(D.items(),key=lambda x:-len(x[1])):
    if k[1]=='out' and len(v)>=3 or len(v)>200: v.sort();o.write('%s n=%d min %s p10 %s med %s p90 %s max %s\n'%(k,len(v),v[0],v[len(v)//10],v[len(v)//2],v[len(v)*9//10],v[-1]))
m=defaultdict(Counter)
for l in open(d+'/mpc.tsv'):
    sk,lv,c,mx,n=map(int,l.split());m[(sk,lv)][c]+=n
o.write('\nmp: skill level datacost : cost*count\n')
for (sk,lv),c in sorted(m.items()):
    if sum(c.values())>=3: o.write('%d %d %s : %s\n'%(sk,lv,S.get(sk,[0]*8)[5],c.most_common(5)))
ch=defaultdict(dict)
for l in open(d+'/CH.tsv'):
    sk,vn,c,n=l.split();ch[int(sk)].setdefault(c,Counter())[M.get(int(vn),[0,0])[1]//10*10]+=int(n)
o.write('\ncard chances: skill card | data chance | by monster level: got/hits\n')
for sk,x in sorted(ch.items()):
    hits=x.get('#',Counter())
    if sum(hits.values())<30: continue
    for b in BS.get(sk,[]):
        if b[0]==25 and str(b[3]) in x or b[0]==25 and b[1]==11 and not b[9]:
            got=x.get(str(b[3]),Counter());o.write('%d %d | %d lvl%s fam%s | %s\n'%(sk,b[3],b[2],C.get(b[3],[0,0,0,0])[1],C.get(b[3],[0,0,0,0])[3],' '.join('%d:%d/%d'%(l,got[l],n) for l,n in sorted(hits.items()) if n>=10)))
o.write('\ntargets: skill who hit area : count-of-targets histogram\n')
t=defaultdict(Counter)
for l in open(d+'/targets.tsv'):
    sk,w,n,c=l.split()
    if S.get(int(sk),[0,0])[1]: t[int(sk)][int(n)]+=int(c)
for sk,c in sorted(t.items()):
    if sum(c.values())>=30: o.write('%d %s : %s\n'%(sk,S[sk][:4],dict(sorted(c.items()))))
o.close()
