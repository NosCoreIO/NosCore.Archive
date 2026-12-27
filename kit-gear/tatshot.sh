# tatshot.sh <prefix>
bash x.sh "
print(str(one('skills'))[:500])
r=one('use_skill',cast_id=41); print(str(r)[:200]); time.sleep(3)
print([x for x in one('packets',last=300) if ' bf 1 ' in x][-3:])
one('screenshot',save='/home/user/re/shots/$1.png')
"
