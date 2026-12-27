def dms(): return [x for x in one('packets',last=3000) if x.startswith('recv dm ') and ' 90 ' in x]
chat('$Buff 21')
t0=time.time(); n=0; k=0; last_s=0; hp=[]
while time.time()-t0<12:
    d=dms()
    if len(d)>n:
        n=len(d); k+=1; time.sleep(.35); print(round(time.time()-t0,1),'landing',k,d[-1][:60]); shot(f'{PFX}-{k}')
    time.sleep(.1)
print(PFX,'landings',k); shot(f'{PFX}-end')
