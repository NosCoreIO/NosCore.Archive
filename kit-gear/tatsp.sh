# tatsp.sh <prefix>: transform, open the tattoo tab, cast a tattoo
bash x.sh "
one('use_item',vnum=901); time.sleep(2); click(14,73); time.sleep(8)
print([x[:120] for x in one('packets',last=400) if ' ski ' in x][-1:])
key('k'); time.sleep(1.2); click(381,433); time.sleep(.5); click(381,433); time.sleep(1)
print([s['name'] for s in one('skills')])
r=one('use_skill',cast_id=41); print(str(r)[:200]); time.sleep(3)
print([x for x in one('packets',last=400) if ' bf 1 ' in x][-2:])
one('screenshot',save='/home/user/re/shots/$1.png')
"
