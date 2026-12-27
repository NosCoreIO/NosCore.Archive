#!/usr/bin/env python3
"""What a party's members are sent, anonymised (roles, never names or ids). usage: pt.py <outfile> <folder>..."""
import sys,os,re
from collections import Counter,defaultdict
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(Client|Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t([RS])\s*\tW\s*\t)(.+)$')
KEEP={'pinit','pidx','pst','infoi','infoi2','msgi','msgi2','sayi','sayi2','at','c_map','out','in','p_clear','dlgi2','drop','get','qsti','mapout','cond','gop','stat','lev','levelup','spk','die','revive','tp'}
I18N={'msgi':(1,2),'msgi2':(1,2),'sayi':(3,4),'sayi2':(3,4),'infoi':(1,),'infoi2':(1,)}
num=re.compile(r'-?\d+$')
def small(x): return x if num.match(x) and len(x)<7 else 'T'
def work(fn):
    C=defaultdict(Counter); me=None; roles={}; party=[]; day=0; lt=None; watch=[]; inparty=False; lastpst={}
    mp=None; mates=set(); members={}; pend=[]; ps=Counter()
    def role(i):
        if i==me: return 'me'
        if i in members: return members[i]
        if i in mates: return 'mate'
        return 'x'
    def sig(f):
        h=f[0]
        if h=='pinit':
            r=[]
            for e in f[2:]:
                q=e.split('|')
                if len(q)>1: r.append(('P:' if q[0]=='1' else 'N:')+(role(q[1]) if q[0]=='1' else 'mate')+'#'+(q[2] if len(q)>2 else '?'))
            return 'pinit %s [%s]'%(f[1],','.join(r))
        if h=='pidx':
            r=[]
            for e in f[2:]:
                q=e.split('.')
                if len(q)>1: r.append(q[0]+'.'+role(q[1]))
            return 'pidx %s [%s]'%('-1' if f[1]=='-1' else 'G',','.join(r))
        if h=='pst' and len(f)>3: return 'pst %s %s #%s'%(f[1],role(f[2]) if f[1]=='1' else 'mate',f[3])
        if h in I18N: return h+' '+' '.join(small(f[i]) for i in I18N[h] if i<len(f))
        if h in('in','out','die','revive','cond','get','spk') and len(f)>2:
            i=f[2] if h!='in' else (f[3] if f[1]=='1' and len(f)>3 and not num.match(f[2]) else f[3] if len(f)>3 else '')
            if h=='in' and f[1]=='1': i=f[4] if len(f)>4 else ''
            return h+' '+f[1]+' '+(role(i) if f[1]=='1' else 'n')
        if h=='at': return 'at'
        if h=='drop': return 'drop v%s owner %s'%(f[1],'-1' if f[-1]=='-1' else role(f[-1]))
        if h=='qsti': return 'qsti'
        return h
    def flush(t,force=False):
        for w in watch[:]:
            if force or t-w[0]>1.2:
                # collapse repeats
                s=[]
                for x in w[2]:
                    if not s or s[-1]!=x: s.append(x)
                C[w[1]][' ; '.join(s[:26])]+=1; watch.remove(w)
    recent=[]
    try: fh=open(fn,encoding='latin1')
    except OSError: return None
    for l in fh:
        m=LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5;c=g[b+4] in('Client','S');p=g[10];f=p.split(' ')
        t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
        if lt is not None and lt-t>43200: day+=86400
        lt=t;t+=day;flush(t)
        if c:
            if f[0].isdigit() and len(f)>1: f=f[1:]
            h=f[0]
            if h.startswith('#pjoin') or h in('pjoin','pleave') or (h=='gop' and len(f)>1):
                a=h.replace('^',' ').split(' ')+f[1:]
                k='C '+a[0]+' '+(a[1] if len(a)>1 else '')+(' '+a[2] if h=='gop' and len(a)>2 else '')+(' party%d'%(1+len(members)) if members else ' solo')
                watch.append([t,k,[]])
            continue
        h=f[0]
        if h=='c_info' and len(f)>6: me=f[6]
        if h not in KEEP: 
            if h=='c_info': watch.append([t,'S c_info '+('party' if members else 'solo'),[]])
            continue
        if h=='at' and len(f)>2:
            me=f[1]
            if members: watch.append([t,'S own map change party%d'%(1+len(members)),[]])
        before=dict(members)
        if h=='pinit':
            ids=[];ms=set()
            for e in f[2:]:
                q=e.split('|')
                if len(q)>1:
                    if q[0]=='1': ids.append(q[1])
                    else: ms.add(q[1])
            mates=ms; old=dict(members)
            members={}
            n=0
            for pos,i in enumerate(ids):
                if i!=me: members[i]=old.get(i) or 'M%d'%(pos+1)
            C['pinit shapes'][sig(f)]+=1
            ev='S pinit %d->%d'%(1+len(old) if old else 0,1+len(members) if members else 0)
            if not any(w[1].startswith(('S own','C ')) for w in watch): 
                watch.append([t,ev,['<before: '+' ; '.join(x for tt,x in recent if t-tt<0.6)+' >']])
        s=sig(f)
        if h=='pst':
            if members or f[1]=='2':
                C['pst shapes']['%s size%d'%(s.replace('M1','M').replace('M2','M').replace('M3','M'),1+len(members))]+=1
                C['pst fields'][str(len(f))]+=1
                if f[1]=='1' and f[2] in members:
                    prev=lastpst.get(f[2])
                    if prev:
                        d=t-prev[0]; C['pst gap member'][('same ' if prev[1]==f[4:] else 'changed ')+('<.5' if d<.5 else '<1.5' if d<1.5 else '1.5-2.5' if d<2.5 else '2.5-5' if d<5 else '>5')]+=1
                    lastpst[f[2]]=(t,f[4:])
                if len(f)>5 and f[1]=='1':
                    C['pst hp%% zero']['%s hp%s'%('member',('0' if f[4]=='0' else '+')+' cur'+('0' if f[6]=='0' else '+'))]+=1
        if h=='levelup' and members and len(f)>1 and f[1] in members: watch.append([t,'S member levelup',[]])
        if h=='get' and members and f[1]=='1' and f[2] in before: watch.append([t,'S member picks up',[]])
        if h=='die' and members and f[1]=='1' and f[2] in before: watch.append([t,'S member dies',[]])
        if h=='out' and members and f[1]=='1' and f[2] in before: watch.append([t,'S member out',[]])
        if h=='in' and members and f[1]=='1' and len(f)>4 and f[4] in before: watch.append([t,'S member in',[]])
        if h in I18N and members:
            C['party lines'][s]+=1
        if h=='drop' and members:
            prv=' | '.join(x for tt,x in recent[-3:] if t-tt<0.4)
            quest='525' in prv
            C['party drops'][('with 525 ' if quest else 'NO 525 ')+('own-1' if f[-1]=='-1' else 'owner '+role(f[-1]))+' f%d'%len(f)+' q'+(f[-2] if len(f)>2 and len(f[-2])<3 else '')]+=1
            if not quest: C['party drop without 525 vnum'][f[1]]+=1
        for w in watch:
            if h in('pst','cond','stat','in','out','spk') and w[1].startswith(('S member pick',)): continue
            if h=='in' and role(f[4] if len(f)>4 else '')=='x': continue
            if h in('in','out') and f[1]!='1': continue
            if h in('spk','stat','cond') : continue
            w[2].append(s)
        if h not in('stat','cond','spk'):
            recent.append((t,s)); recent=recent[-12:]
    flush(0,True)
    return {k:dict(v) for k,v in C.items()}
if __name__=='__main__':
    fs=[os.path.join(r,x) for d in sys.argv[2:] for r,_,xs in os.walk(d) for x in xs if x.lower().endswith(('.txt','.log'))]
    T=defaultdict(Counter)
    with Pool() as p:
        for r in p.imap_unordered(work,fs):
            for k,v in (r or {}).items(): T[k].update(v)
    with open(sys.argv[1],'w') as o:
        o.write('files %d\n'%len(fs))
        for k in sorted(T):
            o.write('\n== %s (%d, %d kinds)\n'%(k,sum(T[k].values()),len(T[k])))
            for s,n in T[k].most_common(14): o.write('%6d  %s\n'%(n,s[:900]))
