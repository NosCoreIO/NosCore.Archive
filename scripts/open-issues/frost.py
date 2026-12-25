# Kills of the thirteen negative-EXP monsters: experience before and after. Numbers only.
import sys,os,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from capread import lines
V={str(v) for v in(543,544,545,546,547,551,552,555,666,668,727,728,729)}
def num(x):
    try:return int(x)
    except:return -1
tot=collections.Counter(); seen=set()
for r in sys.argv[1:]:
  for d,_,fs in os.walk(r):
    for f in fs:
      p=os.path.join(d,f)
      if not f.lower().endswith(('.txt','.log','.json','.jsonl')) or os.path.getsize(p)<2000: continue
      mons={}; me=None; lev=None; mapv=0; pend=None; n=0
      for t,snd,l in lines(p):
        if snd: continue
        a=l.split(' '); h=a[0]
        try:
          if h=='c_info':
            i=next((i for i in range(5,len(a)-9) if a[i].isdigit() and len(a[i])>=4),None)
            if i: me=a[i]
          elif h=='c_map': mapv=num(a[2]); 
          elif h=='in' and a[1]=='3' and a[2] in V: mons[a[3]]=a[2]; tot['seen',a[2],mapv]+=1
          elif h=='su' and a[3]=='3' and a[4] in mons:
            v=mons[a[4]]; tot['hit','me' if a[2]==me else 'type'+a[1],v]+=1
            if a[11]=='0':
              k=(v,t,a[13]); 
              if k in seen: continue
              seen.add(k); tot['kill','me' if a[2]==me else 'type'+a[1],v]+=1; pend=(v,t,lev,a[1],a[2]==me); n=0
          elif h=='lev':
            new=[num(x) for x in a[1:14]]
            if pend: print('map',mapv,'vnum',pend[0],'attacker type',pend[3],'me',pend[4],'level',new[0],'dxp',new[1]-pend[2][1] if pend[2] else None,'lev before',pend[2],'after',new,'lines later',n); pend=None
            lev=new
          if pend:
            n+=1
            if n>12: pend=None
        except IndexError: pass
for k,c in sorted(tot.items(),key=str): print(k,c)
