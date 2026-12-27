#!/usr/bin/env python3
"""Partner sheets with their gear, item-use bars and fairies in recordings. Read-only. Numbers only: no names, no player ids.
usage: r9.py <game8.json> <outdir> <folder>..."""
import sys,os,re,json,hashlib
from collections import Counter,defaultdict
from multiprocessing import Pool
import vals
G=json.load(open(sys.argv[1]));FAIRY={k for k,v in G['I'].items() if v[2]==10}
small=lambda x: x if re.fullmatch(r'-?\d{1,5}',x) else 'B'
def work(fn):
    sheets=set();chg=Counter();ein=defaultdict(set);bars=Counter();nobar=Counter();comp=Counter();fair=set();gain=Counter();ask=Counter()
    inv={};me=None;cur={};bar=None;use=None;kills=Counter();fx={};cards=set()
    try: fh=open(fn,encoding='latin1')
    except OSError: return None
    for l in fh:
        m=vals.LINE.match(l.rstrip('\r\n '))
        if not m: continue
        g=m.groups();b=0 if g[4] else 5;t=int(g[b])*3600+int(g[b+1])*60+int(g[b+2])+float('0.'+(g[b+3] or '0'))
        c=g[b+4] in('Client','S');p=g[10];f=p.split(' ')
        try:
            if c:
                if f[0].isdigit() and len(f)>1: f=f[1:]
                if len(f)==1 and '^' in f[0]: f=f[0].split('^')
                h=f[0].lstrip('#')
                if h=='u_i' and len(f)>5:
                    v=inv.get((f[3],f[4]),'?');mode=f[5]
                    if use: nobar[use[1:]+(use_first,)]+=1
                    use=(t,v,f[3],mode);use_first='nothing'
                    if bar and bar[1]==('u_i',v,mode): comp[(bar[1],bar[2],round((t-bar[0])*2)/2)]+=1;bar=None
                elif bar and h==bar[1][0] and h!='u_i' and (len(bar[1])<2 or (len(f)>1 and small(f[1])==bar[1][1])): comp[(bar[1],bar[2],round((t-bar[0])*2)/2)]+=1;bar=None
                continue
            h=f[0]
            if use:
                if t-use[0]>.6 or h in('delay','pdelay','qna','qnai','qnai2','dlgi','guri','msgi','sayi','infoi','wopen','rdi','sayitemt','c_mode','ivn','bf','eff','modali'):
                    k='nothing' if t-use[0]>.6 else h+(' '+small(f[1])+' '+f[2] if h in('delay','pdelay') else '')
                    nobar[use[1:]+(k,)]+=1;use=None
            i=p.find('e_info ')
            if i>=0 and p[i-1:i] in('',' ','}'):
                q=[x for x in p[i:].split(' ') if '@' not in x];v=q[2].lstrip('-')
                if q[1]=='4' and v in FAIRY:
                    q[11]='own' if q[11]!='0' else '0'
                    fair.add(' '.join(small(x) if j not in(6,10) else x for j,x in enumerate(q[2:18],2)))
                    if h=='e_info':
                        k=(v,q[4])
                        if k in fx and int(q[6])>fx[k][0] and q[11]=='own': gain[(q[4],int(q[6])-fx[k][0],kills['me']-fx[k][1],kills['all']-fx[k][2],'393' if '393' in cards or fx[k][3] else '')]+=1
                        fx[k]=(int(q[6]),kills['me'],kills['all'],'393' in cards)
                elif q[1] in('0','1','2','3','5'): ein[v].add(' '.join(small(x) for x in q[1:20]))
            if h=='c_info': me=f[6]
            elif h in('inv','ivn'):
                for x in f[2:]:
                    q=x.split('.')
                    if len(q)>1: inv[(f[1],q[0])]=q[1]
            elif h=='su' and len(f)>11 and f[3]=='3' and f[11]=='0': kills['all']+=1;kills['me']+=f[2]==me
            elif h=='bf' and f[2]==me:
                q=f[3].split('.')
                if len(q)==3: (cards.discard if q[2]=='0' else cards.add)(q[1])
            elif h in('delay','pdelay') and len(f)>3:
                a=f[3].lstrip('#').split('^');k=(a[0],)+tuple(small(x) for x in a[1:2])
                if a[0]=='u_i' and len(a)>5: k=('u_i',inv.get((a[3],a[4]),'?'),a[5])
                bars[(h,k,f[1],f[2])]+=1;
                bar=(t,k,f[1])
            elif h=='sc_n' and len(f)>38:
                gear=tuple(f[7:11]);st=tuple(f[13:31]);r=(f[2],f[4],gear,st,f[32],f[34],f[38],f[40] if len(f)>40 else '')
                sheets.add(r);o=cur.get(f[3])
                if o and o[1]==r[1] and (o[2]!=gear or o[6]!=r[6] or o[7]!=r[7] or o[3]!=st):
                    d=' '.join('%d:%+d'%(j,int(y)-int(x)) for j,(x,y) in enumerate(zip(o[3],st)) if x!=y)
                    ch=' '.join('%s>%s'%(x,y) for x,y in zip(o[2],gear) if x!=y)
                    chg[(f[2],f[4],ch or '-','m%s>%s'%(o[6],r[6]) if o[6]!=r[6] else '','c%s>%s'%(o[7],r[7]) if o[7]!=r[7] else '',d or 'same','hp%+d'%(int(f[32])-int(o[4])),'mp%+d'%(int(f[34])-int(o[5])))]+=1
                cur[f[3]]=r
        except(ValueError,IndexError): continue
    return sheets,chg,{k:v for k,v in ein.items()},bars,nobar,comp,fair,gain
def main():
    out=sys.argv[2];os.makedirs(out,exist_ok=True);seen=set();u=[]
    for p in sys.argv[3:]:
        for d,_,fs in os.walk(p):
            for x in fs:
                if x.lower().endswith(('.txt','.log')):
                    fn=os.path.join(d,x)
                    try:
                        with open(fn,'rb') as z: q=z.read(60000)
                    except OSError: continue
                    h=hashlib.md5(q).hexdigest()
                    if len(q)>=3000 and h not in seen: seen.add(h);u.append(fn)
    S=set();C=Counter();E=defaultdict(set);B=Counter();N=Counter();K=Counter();F=set();X=Counter();n=0;owns=defaultdict(set)
    with Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
        for r in pool.imap_unordered(work,sorted(u,key=os.path.getsize,reverse=True),1):
            if not r: continue
            n+=1;S|=r[0];C.update(r[1]);B.update(r[3]);N.update(r[4]);K.update(r[5]);F|=r[6];X.update(r[7])
            for s in r[0]:
                for x in s[2]:
                    a=x.split('.')
                    if len(a)==3 and a[0] in r[2]:
                        for e in r[2][a[0]]:
                            w=e.split(' ')
                            if w[0]=='3' or w[2:4]==a[1:]: E[x].add(e)
    def w(name,L):
        with open(os.path.join(out,name),'w') as o: o.write('\n'.join(L)+'\n')
        print(name,len(L),os.path.getsize(os.path.join(out,name)))
    print(n,'recordings')
    w('a_sheets.txt',['npc level | weapon armour gloves boots | atkclass atkup min max hit crit critdmg defup close dodge dist ddodge magic elem fire water light dark | hpmax mpmax morph card']+sorted('%s %s | %s | %s | %s %s %s %s'%(r[0],r[1],' '.join(r[2]),' '.join(r[3]),r[4],r[5],r[6],r[7]) for r in S))
    w('b_changes.txt',['npc level | gear | morph card | stat index:change (0 atkclass,1 atkup,2 min,3 max,4 hit,5 crit,6 critdmg,7 defup,8 close,9 dodge,10 dist,11 ddodge,12 magic,13 elem,14-17 resist) | hp mp *times']+['%s %s | %s | %s %s | %s | %s %s *%d'%(k+(v,)) for k,v in sorted(C.items())])
    w('c_pieces.txt',['worn piece = its e_info fields']+['%s = %s'%(k,e) for k,v in sorted(E.items()) for e in sorted(v)])
    w('d_bars.txt',['packet target ms type *times']+['%s %s %s %s *%d'%(k[0],'.'.join(k[1]),k[2],k[3],v) for k,v in sorted(B.items())])
    w('e_waited.txt',['target ms: seconds until the follow-up *times']+['%s %s: %s'%(k[0],k[1],' '.join('%g*%d'%z for z in sorted(L.items()))) for k,L in sorted(group(K).items(),key=str)])
    w('f_uses.txt',['item pocket mode: first answer *times']+['%s p%s m%s: %s'%(k+(' ; '.join('%s*%d'%z for z in L.most_common(6)),)) for k,L in sorted(group3(N).items())])
    w('g_fairies.txt',['fairy lines, vnum element rate ? exp price ? ? left owner ...']+sorted(F))
    w('h_fairy_gain.txt',['rate gained own_kills all_kills booster *times']+[' '.join(map(str,k))+' *%d'%v for k,v in sorted(X.items(),key=str)])
def group(K):
    R=defaultdict(Counter)
    for (a,b,s),v in K.items(): R[('.'.join(a),b)][s if s<20 else 99]+=v
    return R
def group3(N):
    R=defaultdict(Counter)
    for k,v in N.items(): R[k[:3]][k[3]]+=v
    return R
if __name__=='__main__': main()
