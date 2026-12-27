one('use_item',vnum=906); time.sleep(2); click(14,73); time.sleep(7)
def cast(i):
    m=[m for m in one('client_state',kinds=['monsters'])['monsters'] if m['vnum']==1001][0]
    a=len(one('packets',last=4000)); r=one('use_skill',cast_id=10,target=m['id'],wait=1); 
    if 'error' in str(r): print(str(r)[:200])
    time.sleep(1.6)
    p=one('packets',last=60); b=[x for x in p if re.search(r'recv (stat 6|bf 3 |ct 1 1 .* 876|su 1 1 .* 876)',x)]
    return p,b
print('stat',[x for x in one('packets',last=400) if x.startswith('recv stat')][-1:])
p,b=cast(0); print(b[-6:]); shot(PFX+'-cast1')
land=0;n=1
import itertools
for i in range(7):
    time.sleep(2.2)
    m=[m for m in one('client_state',kinds=['monsters'])['monsters'] if m['vnum']==1001]
    if not m: break
    r=one('use_skill',cast_id=10,target=m[0]['id'],wait=1)
bfs=[x for x in one('packets',last=4000) if x.startswith('recv bf 3 ')]; su=[x for x in one('packets',last=4000) if re.match(r'recv su 1 1 3 \d+ 876',x)]
print('casts',len(su),'cards',len([x for x in bfs if '0.90.' in x]),'of card 90'); shot(PFX+'-end')
