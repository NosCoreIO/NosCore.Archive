# find.py dirs: monster/player skills whose own line takes HP or MP, in any packet log; and sightings of their owners. Numbers only.
import sys,os,re,collections
SK='439 451 452 549 569 678 760 761 762 779 1003 1670 1685 1694 1697 1796'.split(); MO='285 536 600 625 694 715 716 770 772 804 852 854 992 1462 1463 1576 2722 3027 3124 3218'.split()
a=b'|'.join(x.encode() for x in SK); m=b'|'.join(x.encode() for x in MO)
P=re.compile(rb'\b(?:su [123] \d+ [123] \d+ ('+a+rb') |ct [123] \d+ [123] \d+ -?\d+ -?\d+ ('+a+rb')\b|in 3 ('+m+rb') )')
tot=collections.Counter(); n=0
for d in sys.argv[1:]:
    for r,_,fs in os.walk(d):
        for fn in fs:
            if not fn.lower().endswith(('.txt','.log','.jsonl','.tsv','.json','.csv')): continue
            p=os.path.join(r,fn)
            try: data=open(p,'rb').read()
            except OSError: continue
            n+=1; c=collections.Counter()
            for x in P.finditer(data): c[('su' if x[1] else 'ct' if x[2] else 'in')+(x[1] or x[2] or x[3]).decode()]+=1
            if c: print('FILE',n,round(len(data)/1e6,1),'MB',dict(c)); tot.update(c)
print('files',n,'total',dict(tot))
