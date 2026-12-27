# shot.py <prefix>: teleport next to monster 990400, shoot until dead, name each frame by the last blow; then list all blows
import sys,collections; sys.path.insert(0,'/mnt/project-files/side-quests-play-2026-12-24'); from gmlib import *
pre=sys.argv[1]
def su(): return [x.split(' ') for x in one('packets',last=9000) if x.startswith('recv su 3 990400 ')]
gm('$Teleport 2550 20 33',.5); t0=time.time(); i=0; n=len(su()); until=0
while time.time()-t0<55:
    l=su()
    if len(l)>n:
        if l[-1][6]=='431' or any(f[6]=='431' for f in l[n:]): until=time.time()+1.6
        n=len(l)
    if time.time()<until: one('screenshot',save=f'/home/user/re/{pre}-{i:03d}-{l[-1][6]}-{l[-1][14]}.png'); i+=1
    elif me()['hp']<=0: break
c=collections.defaultdict(list)
for f in su(): c[f[6]].append(int(f[14]))
for k,v in c.items(): print('skill',k,len(v),sorted(v))
