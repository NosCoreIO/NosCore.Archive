import json,collections
G=json.load(open('/tmp/k/kit/game.json'))
c=collections.Counter()
for v,l in G['BS'].items():
    for b in l:
        if b[0]==2511:c[(b[1],b[6],b[7])]+=1
print(c.most_common(50))
x=[(v,G['I'][v],b) for v,l in G['BI'].items() if v in G['I'] for b in l if b[0]==2511];print(len(x),x[:30])
