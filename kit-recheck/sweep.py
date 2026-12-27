#!/usr/bin/env python3
"""One pass over every recording, numbers only (no names, no player ids). usage: sweep.py <outdir> <folder>..."""
import sys,re,os,hashlib,json
from collections import Counter,defaultdict
from multiprocessing import Pool
LINE=re.compile(r'^(?:\[(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\] \[World\] \[(Client|Server)\] |(\d\d):(\d\d):(\d\d)(?:\.(\d+))?\s*\t([RS])\s*\tW\s*\t)(.+)$')
I18N={'msgi':1,'msgi2':1,'sayi':3,'sayi2':3,'infoi':0,'infoi2':0,'modali':1,'s_memoi':1,'s_memoi2':1,'qnai':None,'qnai2':None}
def n(x):
    if re.fullmatch(r'-?\d+',x): return x if len(x.lstrip('-'))<7 else 'B'
    return '.'.join(n(y) for y in x.split('.')) if re.fullmatch(r'[-\d.]+',x) and '.' in x and '..' not in x and x[0]!='.' and x[-1]!='.' else 'T'
def work(fn):
    R={k:Counter() for k in('info','cards','cardskill','skills','i18n','items','use','maps','ts','nrun','raid','rank','die','eff','heads','c')}
    me=None;inv={};last=(0,'');lu=None;su=[];day=0;lt=None;mp=0;rows=0;recent=[]
    try: fh=open(fn,encoding='latin1')
    except OSError: return None
    for l in fh:
        m=LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5
        t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
        if lt is not None and lt-t>43200: day+=86400
        lt=t;t+=day;c=g[b+4] in('Client','S');p=g[10];rows+=1
        f=p.split(' ')
        if c:
            if f[0].isdigit() and len(f)>1: f=f[1:]
            h=f[0].lstrip('#')
            if h in('n_run','npc_req','guri','eqinfo','pdtse','up_gr','rd','mg','qt','rstart','treq','preq','sl','ps_op','fstash_e','bp_psel','mledit','u_s','u_as','wear','remove','sell','buy'):
                k=h+' '+' '.join(n(x) for x in f[1:7]) if h in('n_run','guri','pdtse','up_gr','qt','sl','ps_op') else h
                R['nrun'][k]+=1;last=(t,k)
            elif h=='u_i' and len(f)>4:
                v=inv.get((f[3],f[4]),'?')
                if v!='?' or True: last=(t,'use %s'%v);lu=(t,v);R['use'][(v,'#')]+=1
            elif re.fullmatch(r'[A-Za-z_]{2,16}',h) and h not in('walk','ncif','ptctl','say'): last=(t,h);R['c'][h]+=1
            continue
        h=f[0]
        if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]{0,15}',h): continue
        R['heads'][h]+=1
        if h=='c_info' and len(f)>6: me=f[6]
        def kind(a,i): return 'me' if a=='1' and i==me else {'1':'player','2':'npc/mate','3':'monster'}.get(a,a)
        if lu and t-lu[0]<1.5 and h not in('mv','su','st','pst','cond','eff','in','out','dir','bs','ct','bf','rc_blist') or lu and t-lu[0]<1.5 and h in('bf','eff') and len(f)>3 and f[2]==me:
            k=h
            if h in I18N and I18N[h] is not None: k+=' '+' '.join(n(x) for x in f[I18N[h]+1:I18N[h]+2])
            elif h=='guri' or h=='wopen': k+=' '+' '.join(n(x) for x in f[1:3])
            elif h=='ivn' and len(f)>2: k+=' '+n(f[1])+' '+'.'.join(n(y) for y in f[2].split('.')[1:3])
            elif h in('bf','eff'): k+=' '+('.'.join(f[3].split('.')[1:]) if h=='bf' else n(f[3]))
            R['use'][(lu[1],k)]+=1
        if h=='at' and len(f)>2: me=f[1];mp=f[2];R['maps'][mp]+=1
        elif h=='c_map' and len(f)>2: mp=f[2]
        elif h in('inv','ivn') and len(f)>1:
            for x in f[2:]:
                q=x.split('.')
                if len(q)>1:
                    inv[(f[1],q[0])]=q[1]
                    if q[1] not in('-1','0'): R['items'][('L' if q[1].startswith('-') else '')+q[1].lstrip('-')+(' r%s'%q[2] if f[1]=='0' and len(q)>2 else ''),h+f[1]]+=1
        elif h=='su' and len(f)>5:
            su.append((t,f[4],f[5],kind(f[1],f[2])));su=su[-12:]
            R['skills'][(f[5],kind(f[1],f[2])+'>'+kind(f[3],f[4]))]+=1
        elif h=='bf' and len(f)>4:
            q=f[3].split('.')
            if len(q)==3:
                k=kind(f[1],f[2]);R['cards'][(q[1],k,q[0] if len(q[0])<5 else 'B',n(q[2]),n(f[4]))]+=1
                for x in su:
                    if t-x[0]<.3 and x[1]==f[2]: R['cardskill'][(q[1],k,x[2],x[3])]+=1
        elif h in I18N and I18N[h] is not None and len(f)>I18N[h]+1:
            i=I18N[h]+(1 if h=='sayi2' and not f[3].isdigit() else 0);a=' '.join(n(x) for x in f[i+2:i+7])
            R['i18n'][(h,(n(f[1])if h[:3]=='msg' else n(f[i]) if h[:4]=='sayi' else ''),n(f[i+1]) if len(f)>i+1 else '',a,last[1] if t-last[0]<1 else '',mp)]+=1
        elif h in('qnai','qnai2','dlgi','dlgi2'):
            R['i18n'][(h,'',' '.join(re.sub(r'[^\d^#a-z_ -]','',x) if len(x)<40 and not re.search(r'\d{7}',x) and re.fullmatch(r'[#\w^-]+',x) and (x[0]=='#' or x.isdigit()) else 'T' for x in f[1:7]),'',last[1] if t-last[0]<1 else '',mp)]+=1
        elif h=='rbr' and len(f)>4: R['ts'][' '.join(n(x) for x in re.split(r'[ ]',p)[1:5])]+=1
        elif h in('raid','score','ta_m','fmi','bsinfo'): R['raid'][h+' '+' '.join(n(x) for x in f[1:4])]+=1
        elif h=='die' and len(f)>4 and f[4]==me: R['die'][mp]+=1
        if h in('e_info','sayitemt') or h=='rc_blist':
            L=[]
            if h=='e_info': L=[f[1:]]
            elif h=='sayitemt':
                for i in range(6,len(f)):
                    if f[i].lstrip('#') in('e_info','slinfo','IconInfo','pslinfo'): L=[([] if f[i].endswith('e_info') else [f[i].lstrip('#')])+f[i+1:]]; break
            else:
                for r in f[2:]:
                    q=r.split('|')
                    if len(q)>14:
                        R['items'][(q[3].lstrip('-')+' r%s'%q[10],'bazaar')]+=1
                        L.append(q[14].split('^') if len(q)==15 else '|'.join(q[14:]).split('^'))
            for x in L: R['info'][(h,' '.join(n(y) for y in x[:60]))]+=1
        if h=='sc_n' and len(f)>40:
            R['rank'][('sc_n',f[2])+tuple('.'.join(n(y) for y in x.split('.')) for x in f[7:11]+f[12:30]+f[38:46])+(f[4],)]+=1
        if h=='in' and f[1]=='2' and len(f)>20: R['rank'][('in',f[2])+tuple(n(x) for x in f[8:9]+f[12:])]+=1
        if h=='pski': R['rank'][('pski',)+tuple(n(x) for x in f[1:])]+=1
    return rows,{k:dict(v) for k,v in R.items()}
def main():
    out=sys.argv[1];os.makedirs(out,exist_ok=True);seen=set();u=[]
    for p in sys.argv[2:]:
        for d,_,fs in os.walk(p):
            for x in fs:
                if x.lower().endswith(('.txt','.log')):
                    fn=os.path.join(d,x)
                    try: q=open(fn,'rb').read(60000)
                    except OSError: continue
                    if len(q)<3000: continue
                    h=hashlib.md5(q).hexdigest()
                    if h not in seen: seen.add(h);u.append(fn)
    u.sort(key=os.path.getsize,reverse=True)
    T=defaultdict(Counter);F=defaultdict(Counter);nf=nr=0
    with Pool(max(2,(os.cpu_count() or 4)-1)) as pool:
        for r in pool.imap_unordered(work,u):
            if not r or r[0]<50: continue
            nf+=1;nr+=r[0]
            for k,v in r[1].items():
                for a,b in v.items(): T[k][a]+=b;F[k][a]+=1
    for k in T:
        with open(os.path.join(out,k+'.tsv'),'w',encoding='utf-8') as o:
            for a,b in sorted(T[k].items(),key=lambda x:(str(x[0]))):
                o.write('%s\t%d\t%d\n'%('\t'.join(str(y) for y in a) if isinstance(a,tuple) else a,b,F[k][a]))
    print(nf,'files',nr,'lines',{k:(len(v),os.path.getsize(os.path.join(out,k+'.tsv'))//1024) for k,v in T.items()})
if __name__=='__main__': main()
