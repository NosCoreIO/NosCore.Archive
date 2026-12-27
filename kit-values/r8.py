# PFX=before|after : Illumination at low HP, then the information window of a rarity 7 armour
def st(): return [x for x in one('packets',last=3000) if x.startswith('recv stat ')][-1]
chat('$CreateItem 4014 0'); chat('$CreateItem 4014 7')
print(st()); chat('$Buff 621'); time.sleep(.8); shot(f'{PFX}-heal'); print(st())
time.sleep(1); key('Escape'); time.sleep(.5); key('i'); time.sleep(1.5)
one('click',x=1409,y=600,button='right'); time.sleep(1.5); shot(f'{PFX}-info')
print([x for x in one('packets',last=100) if 'e_info' in x])
