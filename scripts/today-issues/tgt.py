# tgt.py hits3.jsonl.gz <cards15.txt> : player hits on monsters that carry a card of type 15
import gzip,json,sys,collections
K=set(open(sys.argv[2]).read().split()); R=[json.loads(l) for l in gzip.open(sys.argv[1],'rt')]; tab=[json.loads(x) for x in R.pop()['tab']]
g=collections.Counter()
for r in R:
    for c in tab[r['mb']].split('|'):
        if c.split(':')[0] in K: g[r['k'],c.split(':')[0],r['f']]+=1
print('hits on a target with a card of type 15:',g.most_common(40))
