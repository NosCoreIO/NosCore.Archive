#!/usr/bin/env python3
"""What changed around a mage between hits of skill 260, numbers only. usage: q7.py out.txt folder..."""
import sys,os,hashlib,re
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ctx import parse
SHOW={'sc','equip','pairy','pinit','pst','sc_n','sc_p','eq','fd','rage','sp','c_mode','cond','bf','bf_e','pclear','at','lev','tit','fs','gidx','raidst','eff_s','static_effects','umi','vb','mslot','wear','remove','titinfo','effect','fb','rsfi','ivn','cmode','ta_ps'}
num=lambda x:'.'.join(y if re.fullmatch(r'-?\d{1,5}',y) else '#' for y in x.split('.'))
def work(fn):
    O=[];me=None;mob={};lv=0;cl=0;prev={};pend=[]
    for l in open(fn,encoding='latin1'):
        r=parse(l)
        if not r: continue
        t,c,p=r;f=p.split(' ');h=f[0]
        try:
            if c:
                h=f[0] if not f[0].isdigit() else f[1]
                if h in('wear','remove','u_i','n_run','upgrade','up_gr') and lv in(24,27): pend.append('C '+' '.join(num(x) for x in p.split(' ')[1:7]) if f[0].isdigit() else 'C '+h)
                continue
            if h=='c_info': me=f[6];cl=int(f[11])
            elif h=='lev':
                lv=int(f[1]);continue
            elif h=='c_map': mob.clear()
            elif h=='in' and f[1]=='3': mob[f[3]]=f[2]
            if cl!=3 or lv not in(24,27): pend=[];continue
            if h=='su' and f[1]=='1' and f[2]==me and f[5] in('260','262') and f[4] in mob and f[14]=='0':
                O.append((pend,'%s %s on %s: %s'%('%02d:%02d:%02d'%(t//3600%24,t//60%60,t%60),f[5],mob[f[4]],f[13])));pend=[]
            elif h in SHOW or h.startswith(('pair','equip','sc')):
                if h in('bf','cond','pairy','eq','c_mode','gidx','bf_e','eff_s') and me not in f[1:3]: continue
                x=h+' '+' '.join(num(y) for y in f[1:26])
                if prev.get(h)!=x or h=='bf': pend.append(x);prev[h]=x
        except (IndexError,ValueError): pass
    return O
if __name__=='__main__':
    fs=[os.path.join(d,x) for p in sys.argv[2:] for d,_,n in os.walk(p) for x in n if x.lower().endswith(('.txt','.log'))]
    best={}
    for x in sorted(fs):
        k=hashlib.md5(open(x,'rb').read(60000)).hexdigest()
        if k not in best or os.path.getsize(x)>os.path.getsize(best[k]): best[k]=x
    with Pool(7) as p, open(sys.argv[1],'w') as o:
        for i,O in enumerate(p.imap(work,sorted(best.values()))):
            if not O: continue
            o.write('## recording %d\n'%i)
            for pend,x in O:
                for y in pend[-14:]: o.write('   '+y+'\n')
                o.write(x+'\n')
