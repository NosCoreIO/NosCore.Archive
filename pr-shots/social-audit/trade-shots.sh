#!/bin/bash
# usage: trade-shots.sh <checkout> <prefix> : Buddy (bot) opens a private shop, Tester targets Buddy and presses Trade
bash /home/user/re/scripts/shop-run.sh $1 $2
R() { curl -s -X POST 127.0.0.1:9555 -d "$1" | cut -c1-600; }
echo "shop" >> /home/user/re/bot-$2/in; sleep 4
R '[["select",{"id":2,"kind":"player"}],["sleep",{"ms":1200}],["click",{"x":1059,"y":65}],["sleep",{"ms":2000}],["screenshot",{},"'$2'-result"],["packets",{"last":4,"direction":"send"}],["packets",{"last":6,"direction":"recv","contains":"info"}],["packets",{"last":4,"direction":"recv","contains":"exc"}]]'
tail -5 /home/user/re/bot-$2.log
