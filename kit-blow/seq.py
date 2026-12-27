# seq.py dirs: the lines around blows of skills 439, 451, 452 and 1796: HP before, HP in the blow's line, HP loss lines after. Numbers only.
import sys,os,re,collections
S={b'439',b'451',b'452',b'1796'}; HIT=re.compile(rb'\bsu [123] \d+ [123] \d+ (?:439|451|452|1796) ')
L=re.compile(rb'(?:^|[\s"\]])((?:su|dm|stat|c_info|bf) [^\r\n"]*)')
out=collections.defaultdict(list); seen=set()
for a in sys.argv[1:]:
    for r,_,fs in os.walk(a):
        for fn in fs:
            if not fn.lower().endswith(('.txt','.log','.jsonl','.tsv')): continue
            data=open(os.path.join(r,fn),'rb').read()
            if not HIT.search(data): continue
            h={}; me=None; hits=[]; ev=[]
            for x in L.finditer(data):
                f=x[1].split(b' ')
                try:
                    if f[0]==b'c_info': me=(b'1',f[6]); continue
                    if f[0]==b'su':
                        k=(f[3],f[4]); hp=(int(f[16]),int(f[17])) if len(f)>17 else (int(f[12]),100)
                        if f[5] in S: hits.append((len(ev),f[5].decode(),k,'by %s on %s%s dmg %s mode %s alive %s hp%% %s before %s in line %s'%(f[1].decode(),f[3].decode(),' (itself)' if (f[1],f[2])==k else '',*[z.decode() for z in (f[13],f[14],f[11],f[12])],h.get(k),hp)))
                        ev.append((k,'su %s dmg %s hp %s'%(f[5].decode(),f[13].decode(),hp))); h[k]=hp
                    elif f[0]==b'dm': ev.append(((f[1],f[2]),'dm '+b' '.join(f[3:]).decode()))
                    elif f[0]==b'stat' and me: h[me]=(int(f[1]),int(f[2])); ev.append((me,'stat %s mp %s'%(h[me],f[3].decode())))
                    elif f[0]==b'bf': ev.append(((f[1],f[2]),'card '+f[3].decode()))
                except (IndexError,ValueError): continue
            for i,s,k,t in hits:
                line=t+' | then '+' ; '.join(e for w,e in ev[max(0,i-3):i+25] if w==k and not e.startswith('x'))
                if line not in seen: seen.add(line); out[s].append(line)
for s in sorted(out,key=int):
    print('skill',s,'different blows',len(out[s])); step=max(1,len(out[s])//14)
    for t in out[s][::step][:15]: print('  ',t[:420])
