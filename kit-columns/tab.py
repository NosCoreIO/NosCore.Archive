#!/usr/bin/env python3
"""Short text tables from rec.py's output. Skill, card and count numbers only.  usage: tab.py <game.json> <out1.json>"""
import sys,json
from collections import Counter,defaultdict
G=json.load(open(sys.argv[1]));R=json.load(open(sys.argv[2]))
FIX=set("209 235 236 237 368 389 460 651 815 817 845 849 893 894 903 909 938 947 967 1062 1076 1098 1119 1122 1135 1136 1137 1177 1191 1192 1193 1194 1195 1327 1332 1347 1396 1613 1621 1648 1728 1737 1747 1753 1755 1765 1787 1791 1857 1861 1864 1874 1876 1958 1960 1965 1969 1979 1980 1983 1984 1985 1990 1992 1993 2011".split())
print('FIXED: skill base | announced(cards)xN ...')
c=defaultdict(Counter)
for s,cd,cards,l,n in R['CD']: c[s][(cd,cards)]+=n
for s in sorted(c,key=int):
    held=[k for k in c[s] if k[1]]
    if s in FIX: print(s,G['cd'].get(s),'|',' '.join(f'{a}({b})x{n}' for (a,b),n in c[s].most_common(8)))
print('OTHERS SHORTENED: cards | skills shorter / same / longer than data')
o=defaultdict(Counter)
for s in c:
    if s in FIX or not G['cd'].get(s): continue
    for (a,b),n in c[s].items():
        if b: d=int(a)-G['cd'][s]; o[b]['<' if d<0 else '=' if d==0 else '>']+=n
for b,k in sorted(o.items(),key=lambda x:-sum(x[1].values()))[:25]: print(b,dict(k))
h=defaultdict(Counter);l=defaultdict(Counter)
for s,w,r,to,n in R['H']: h[s,w][r if r=='cast' else r+'>'+to]+=n
for s,w,r,to,cd,on,n in R['L']: l[s,w,cd][r+'>'+to+('*' if on else '')]+=n
print('LANDED: value skill who card chance | casts and hits | landings (* = was on already)')
for v in(1,2,4,5,0,3):
    rows=[]
    for s,t in G['T'].items():
        for cd,ch,who in t:
            if who!=v: continue
            for w in('me','k3','k2','k1'):
                if (s,w) in h and (l.get((s,w,str(cd))) or v in(1,2,4,5)):
                    rows.append((sum(h[s,w].values()),f"{v} {s} {w} {cd} {ch:g} | {' '.join(f'{a}:{n}' for a,n in h[s,w].most_common(7))} | {' '.join(f'{a}:{n}' for a,n in l[s,w,str(cd)].most_common(7))}"))
    rows.sort(reverse=True)
    for _,x in rows[:{0:12,3:25}.get(v,60)]: print(x)
