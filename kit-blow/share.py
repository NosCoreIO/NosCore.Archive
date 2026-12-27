# share.py dirs: blows of skill 451 whose follow-up is not a tenth of the target's maximum HP: what the target is and which cards it holds. Numbers only.
import sys,os,re,collections
HIT=re.compile(rb'\bsu 3 \d+ [123] \d+ 451 '); L=re.compile(rb'(?:^|[\s"\]])((?:su|dm|in|bf|c_info|c_map|sc_n|sc_p|pst) [^\r\n"]*)')
c=collections.defaultdict(collections.Counter)
for a in sys.argv[1:]:
    for r,_,fs in os.walk(a):
        for fn in fs:
            if not fn.lower().endswith(('.txt','.log','.jsonl','.tsv')): continue
            data=open(os.path.join(r,fn),'rb').read()
            if not HIT.search(data): continue
            v={}; cards=collections.defaultdict(dict); pend={}; me=None; own={}
            for x in L.finditer(data):
                f=x[1].split(b' ')
                try:
                    k=(f[1],f[2])
                    if f[0]==b'in' and f[1]==b'2': v[(b'2',f[3])]=int(f[2]); 
                    elif f[0]==b'c_info': me=(b'1',f[6])
                    elif f[0]==b'sc_n': own[(b'2',f[1])]='partner'
                    elif f[0]==b'sc_p': own[(b'2',f[1])]='pet'
                    elif f[0]==b'bf':
                        p=f[3].split(b'.'); i=int(p[1])
                        if p[2]==b'0': cards[k].pop(i,None)
                        else: cards[k][i]=1
                    elif f[0]==b'su' and f[5]==b'451': pend[(f[3],f[4])]=int(f[17])
                    elif f[0]==b'dm' and k in pend:
                        m=pend.pop(k); d=int(f[3])
                        if d==0: continue
                        kind='player%s'%(' (me)' if k==me else '') if k[0]==b'1' else '%s %s'%(own.get(k,'other'),v.get(k))
                        c[(kind,m,d,'tenth' if d==m//100*10 else 'ratio %.4f'%(m/10/d))][tuple(sorted(cards[k]))]+=1
                except (IndexError,ValueError): continue
for k,n in sorted(c.items(),key=str): print(*k,'x',sum(n.values()),'cards',[list(q) for q,_ in n.most_common(3)])
