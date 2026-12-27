cd /home/user/re; kill $(cat pids/live) $(cat pids/live.hold) 2>/dev/null
timeout 150 bash gearup.sh $1 $2 >gearup.log 2>&1 </dev/null; tail -n 1 gearup.log | cut -c1-80
timeout 100 python3 duel.py $(python3 -c "import json;print(len(json.load(open('gear.names'))))") ${3:-8} > duel.out 2>&1
python3 - <<'P'
import json,re
n=json.load(open('gear.names'))
for l in open('duel.out'):
    m=re.match(r'\s+pair (\d+): (.*)',l)
    if m: print(n[int(m[1])],'|',m[2][:190])
P
