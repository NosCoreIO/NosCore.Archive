# fixedhits.py <captures folder> : numbers only, no names. Blows on monsters bearing card 37/32, and monsters' blows on pets and partners in raid rooms and Act 4.
import re,os,sys,collections
from concurrent.futures import ProcessPoolExecutor
F=set("291 383 384 385 386 387 390 414 428 429 430 431 432 449 451 531 532 558 756 773 786 787 797 798 799 835 965 966 982 983 984 986 987 1383 1408 1409 1410 1447 1452 1541 1587 1588 1589 1606 1607 1608 1609 1610 1611 1612 1725 1726 1727 1728 1921 2012 2013 2016 2348 2349 2355 2356 2372 2373 2374 2376 2377 2379 2535 2550 2558 2716 2766 2767 2768 3260 3261 3262".split())
def run(f):
    H=collections.defaultdict(list);M=collections.defaultdict(list);vn={};mv={};cur='?';raid=False
    for l in open(f,encoding='latin1',errors='replace'):
        m=re.search(r'(?:\[Server\]\s+|^)((?:in|su|c_map|rboss|sc_n|sc_p) .*)',l)
        if not m: continue
        p=m[1].split(' ')
        try:
            if p[0]=='c_map': cur=p[2]; vn={}; raid=False
            elif p[0]=='rboss': raid=raid or p[1]!='-1'
            elif p[0]=='in' and p[1]=='3': vn[p[3]]=p[2]
            elif p[0]=='in' and p[1]=='2': mv[p[3]]=p[2]
            elif p[0] in('sc_n','sc_p'): mv[p[3]]=p[2]
            elif p[0]=='su':
                d=int(p[13])
                if p[3]=='3' and vn.get(p[4]) in F: H[vn[p[4]]].append((p[1],d,int(p[12]),p[14],p[4]))
                if p[1]=='3' and p[3]=='2' and (raid or cur.isdigit() and 128<=int(cur)<=155): M[(cur,vn.get(p[2],'?'),p[5])].append((d,int(p[12]),p[11]))
        except (IndexError,ValueError): pass
    return dict(H),dict(M)
if __name__=='__main__':
    files=[os.path.join(r,x) for r,_,n in os.walk(sys.argv[1]) for x in n if x.lower().endswith(('.txt','.log'))]
    H=collections.defaultdict(list);M=collections.defaultdict(list)
    with ProcessPoolExecutor() as P:
        for h,m in P.map(run,files):
            for k,v in h.items(): H[k]+=v
            for k,v in m.items(): M[k]+=v
    print(len(files),'files')
    for v,d in sorted(H.items(),key=lambda x:int(x[0])):
        c=collections.Counter(x[1] for x in d); ids={}; s=[]
        for a,dm,hp,mode,i in d:
            if len(s)<12: s.append(f'{a}:{dm}:{ids.get(i,100)}>{hp}:{mode}')
            ids[i]=hp
        print('ON',v,'n',len(d),'distinct',len(c),'top',c.most_common(6),'max',max(c),'|',' '.join(s))
    for (cur,v,s),d in sorted(M.items(),key=lambda x:(int(x[0][0]) if x[0][0].isdigit() else 0,x[0])):
        l=[x[0] for x in d if x[0]>0]
        if len(d)>=5: print('MATE map',cur,'mon',v,'sk',s,'n',len(d),'miss',len(d)-len(l),'avg',sum(l)//max(1,len(l)),'max',max(l or [0]),'falls',sum(x[2]=='0' for x in d))
