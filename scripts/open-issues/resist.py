# Character window resistances while a "+X% resistance" costume piece is worn, taken off or put on. Item numbers only.
import sys,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from capread import lines
V={4408,4409,4410,4411,4533,4534,4535,4536,4540,4542,4567,4568,4569,4570,8370,8371,8372,8373,8408,8409,8410,8411,8415,8417,8431,8432,8433,8434}
seen=set()
def work(p):
  out=[]; worn=(); res=None; last=None; cards=set()
  try:
    for t,snd,l in lines(p):
      if snd: continue
      h=l.split(' ',1)[0]
      if h=='equip':
        worn=tuple(sorted(int(m[2]) for m in re.finditer(r'(?:^| )(\d+)\.(\d+)\.',l)))
      elif h=='sc':
        a=l.split(' '); res=tuple(a[21:25]) if len(a)>24 else tuple(a[-4:])
      elif h=='bf':
        m=re.search(r' (\d+)\.(\d+)\.(\d+)',l)
        continue
      else: continue
      k=(worn,res)
      if k!=last: out.append((t,h,worn,res)); last=k
  except Exception as e: out.append((0,'err',str(e)[:80],None))
  return p,out
if __name__=='__main__':
  import multiprocessing as mp
  fs=[os.path.join(d,f) for r in sys.argv[1:] for d,_,x in os.walk(r) for f in x if f.lower().endswith(('.txt','.log','.json','.jsonl')) and os.path.getsize(os.path.join(d,f))>2000]
  with mp.Pool(max(2,(os.cpu_count() or 4)-2)) as pool:
    n=0
    for p,o in pool.imap_unordered(work,fs):
      if not any(V&set(w) for _,_,w,_ in o if isinstance(w,tuple)): continue
      n+=1; prev=None; c=0
      print('# file',n)
      for t,h,w,r in o:
        k=(w,r)
        if k in seen or c>40: continue
        seen.add(k); c+=1; print(h,'worn',' '.join(map(str,w)),'| special',sorted(V&set(w)),'| res',r)
  print('files',len(fs),'with such a piece',n)
