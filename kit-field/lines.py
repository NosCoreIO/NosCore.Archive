# lines.py bossdata.json dirs: monster skills whose own line takes HP or MP: what follows their blow. Numbers only.
import sys,os,re,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bossrec as B
S={'439','569','549','760','761','762','779','451','452','678','1003','1670','1685','1694','1697'}
B.KEEP=re.compile(rb'(?:^|[\s"\]])(?:c_map|su|dm|stat) ')
PAT=re.compile(rb'su 3 \d+ [12] \d+ (?:'+b'|'.join(x.encode() for x in S)+rb') ')
n=collections.Counter();c=collections.defaultdict(list)
for a in sys.argv[2:]:
    for r,_,fs in os.walk(a):
        for fn in fs:
            p=os.path.join(r,fn)
            if not fn.lower().endswith(('.txt','.log','.jsonl','.tsv')) or not PAT.search(open(p,'rb').read()): continue
            pend={}
            for t,l in B.lines(p):
                f=l.split(' ')
                try:
                    if f[0]=='su' and f[1]=='3' and f[5] in S and f[3] in '12':
                        k=(f[3],f[4]);pend[k]=(t or 0,f[5],f[13],f[14],f[11],f[16],f[17]);n[f[5]]+=1
                    elif f[0]=='su' and (f[3],f[4]) in pend: pend.pop((f[3],f[4]))
                    elif f[0]=='dm' and (f[1],f[2]) in pend:
                        w=pend.pop((f[1],f[2]))
                        if (t or 0)-w[0]<1.5: c[w[1]].append('blow %s mode %s alive %s hp %s/%s then dm %s after %.2f s'%(*w[2:],' '.join(f[3:]),(t or 0)-w[0]))
                except (IndexError,ValueError,TypeError): continue
for k in sorted(S,key=int):
    print('skill',k,'blows',n[k],'followed by dm',len(c[k]))
    for x in c[k][:12]: print('   ',x)
