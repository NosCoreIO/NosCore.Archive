# gearup.sh <checkout> [indices]: bots made, servers up, bots in
cd /home/user/re; python3 gear.py $2 || exit 1; n=$(python3 -c "import json;print(len(json.load(open('gear.names'))))")
C=""; for i in $(seq $((2*n))); do C="$C 1:0:401:0:4851"; done
LV=90 CHARS="$C" FAIRYV=4129 SQL="$(cat gear.sql)" bash stackup.sh $1
W=""; for i in $(seq 0 $((2*n-1))); do W="$W d$i"; done; setsid timeout 90 bash live.sh "$W" </dev/null >live.out 2>&1; tail -n 2 live.out | cut -c1-300
