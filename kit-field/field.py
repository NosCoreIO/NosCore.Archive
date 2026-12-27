# field.py bossdata.json dirs... : field bosses and Castra in the recordings. Numbers only, no names or player ids.
import sys,os,collections,json,multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bossrec as B
W={285,598,601,2706}
def one(a):
    fi,p=a; kind={};mp_=-1;out=[];seen=set();fight={}
    B.KEEP=__import__('re').compile(rb'(?:^|[\s"\]])(?:c_map|in [39]|su|ct|st 3|die|drop|out 3|rboss|raid|raidbf|raidmbf|bf 3|c_mode 3|msgi|eff 3|sayi|gp|guri|tp 3) ')
    try:
        for t,l in B.lines(p):
            f=l.split(' ');h=f[0]
            try:
                if h=='c_map': mp_=B.num(f[2]);kind={}
                elif h=='in' and f[1]=='3':
                    kind[f[3]]=B.num(f[2])
                    if B.num(f[2]) in W: out.append((t,mp_,'in',B.num(f[2]),f[4],f[5],f[7] if len(f)>7 else ''))
                    elif fight.get(mp_) and fight[mp_][0]==285 and t is not None and t-fight[mp_][1]<600: out.append((t,mp_,'spawn',B.num(f[2]),f[4],f[5]))
                elif h=='su':
                    a_=kind.get(f[2]) if f[1]=='3' else None; b=kind.get(f[4]) if f[3]=='3' else None
                    if a_ in W: out.append((t,mp_,'does',a_,B.num(f[5]),'on',f[3],'dmg',f[13],'mode',f[14],'alive',f[11],'hp',f[12])); fight.setdefault(mp_,(a_,t))
                    if b in W: out.append((t,mp_,'takes',b,'from',f[1],'skill',f[5],'dmg',f[13],'mode',f[14],'alive',f[11],'hp',f[12])); fight.setdefault(mp_,(b,t))
                elif h=='ct' and f[1]=='3' and kind.get(f[2]) in W: out.append((t,mp_,'ct',kind[f[2]],*f[5:8]))
                elif h in('st','c_mode','eff','bf','die','out','tp') and f[1]=='3' and kind.get(f[2]) in W: out.append((t,mp_,h,kind[f[2]],*f[3:9]))
                elif h in('rboss','raidbf','raidmbf') and mp_ in(2501,2502): out.append((t,mp_,h,*[x if len(x)<9 else '#' for x in f[1:]][:8]))
                elif h=='msgi' and mp_ in(2501,2502): out.append((t,mp_,h,*[x for x in f[1:] if B.num(x)!=-9999]))
                elif h=='drop' and any(w[2]=='takes' and w[10+1-1]=='0' for w in out[-6:]): out.append((t,mp_,'drop',f[1],'n',f[5]))
            except (IndexError,ValueError): continue
    except OSError: pass
    return fi,out
def main():
    B.init(sys.argv[1]); files=[]
    for a in sys.argv[2:]:
        for r,_,fs in os.walk(a): files+=[os.path.join(r,f) for f in fs if f.lower().endswith(('.txt','.log','.jsonl','.tsv'))]
    sz=set();L=[]
    for f in sorted(files):
        z=os.path.getsize(f)
        if z and z not in sz: sz.add(z);L.append(f)
    done=set()
    with mp.Pool(max(2,(os.cpu_count() or 4)-1)) as p:
        for fi,o in p.imap_unordered(one,enumerate(L)):
            c=collections.Counter((w[1],w[2],w[3]) for w in o if w[2] in('in','does','takes'))
            if not c: continue
            print('FILE',fi,dict(c))
            fights=[w for w in o if w[2] not in('in',)]
            sig=str(fights[:5])
            if not fights or sig in done: print('  no fight or seen already'); continue
            done.add(sig); t0=next((w[0] for w in fights if w[0]),0) or 0
            for w in o[:1500]: print('  ',round((w[0] or t0)-t0,1),*w[1:])
    print('files',len(L))
if __name__=='__main__': main()
