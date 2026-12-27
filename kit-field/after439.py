# after439.py bossdata.json dirs: HP % of everybody in Dark Castra's fight, around her casts. Targets are numbered, no ids or names.
import sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bossrec as B,re
B.KEEP=re.compile(rb'(?:^|[\s"\]])(?:c_map|at|in [123]|su|st|stat|pst|bf|dm|rc|die|eff|cond|cancel|c_info|raidbf) ')
for a in sys.argv[2:]:
    for r,_,fs in os.walk(a):
        for fn in fs:
            p=os.path.join(r,fn)
            if not fn.lower().endswith(('.txt','.log','.jsonl','.tsv')) or b'in 3 285 ' not in open(p,'rb').read(): continue
            m=0;boss=None;no={};t0=None;out=[];me=None
            for t,l in B.lines(p):
                f=l.split(' ');h=f[0]
                try:
                    if h=='c_map': m=B.num(f[2])
                    elif h=='at': me=f[1]
                    if m!=2502: continue
                    if t0 is None: t0=t or 0
                    n=lambda ty,i: '%s%d%s'%({'1':'P','2':'M','3':'X'}.get(ty,ty),no.setdefault((ty,i),len(no)+1),'*' if i==me and ty=='1' else '')
                    if h=='in' and f[1]=='3' and f[2]=='285': boss=f[3]
                    elif h=='su' and f[3] in'12': out.append((t-t0,'su',('BOSS' if f[2]==boss else 'by'+f[1])+'/'+f[5],'on',n(f[3],f[4]),'dmg',f[13],'mode',f[14],'hp%',f[12]))
                    elif h=='st' and f[1] in'12': out.append((t-t0,'st',n(f[1],f[2]),'lvl',f[3],'hp%',f[5],'hp',f[7] if len(f)>7 else '','cards',' '.join(f[9:]) if len(f)>9 else ''))
                    elif h=='stat': out.append((t-t0,'stat own hp',f[1],'of',f[2],'mp',f[3]))
                    elif h=='pst': out.append((t-t0,'pst',n(f[1],f[2]),*f[4:9]))
                    elif h in('dm','rc') and f[1] in'12': out.append((t-t0,h,n(f[1],f[2]),f[3]))
                    elif h=='bf' and f[1] in'12': out.append((t-t0,'bf',n(f[1],f[2]),f[3]))
                except (IndexError,ValueError,TypeError): continue
            hits=[w for w in out if w[1]=='su' and w[2]=='BOSS/439']; who={w[4] for w in hits}
            print('hits',len(hits))
            for w in out:
                if w[1]=='stat own hp' or any(x in who for x in w[2:5]): print(round(w[0],2),*w[1:])
            print('=== everybody hit by 443'); 
            for w in out:
                if w[1]=='su' and w[2].startswith('BOSS'): print(round(w[0],2),*w[1:])
