def P4(): return one('packets',last=4000)
chat('$SpawnMonster 1244 1'); time.sleep(1.5)
mid=max(m['id'] for m in one('client_state',kinds=['monsters'])['monsters'] if m['vnum']==1244); print('mid',mid)
t0=time.time(); done=0; hits=0; st=0; k=0; seen=[]
while time.time()-t0<55:
    p=P4(); q=p[max(0,len(p)-4000):]
    su=[x for x in q if re.match(f'recv su 3 {mid} 1 1 ',x)]; bf=[x for x in q if re.match(r'recv bf 1 1 0\.194\.',x)]
    if len(bf)>st and not k: k=1; shot(PFX+'-stun')
    hits,st=len(su),len(bf)
    hp=[x for x in q if x.startswith('recv stat')][-1:]
    if hp and int(hp[0].split()[2])<900: break
    time.sleep(.4)
print(PFX,'blows',hits,'stuns',st,hp,round(time.time()-t0)); shot(PFX+'-stunend')
