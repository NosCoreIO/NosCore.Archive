#!/bin/bash
# usage: close-shots.sh <checkout> <prefix> : Tester opens a private shop, says hello, then closes it
bash /home/user/re/scripts/own-shop.sh $1 $2
R() { curl -s -X POST 127.0.0.1:9555 -d "$1" | cut -c1-900; }
R '[["press_key",{"key":"KeyK"}],["sleep",{"ms":800}],["click",{"x":304,"y":206,"double":true}],["sleep",{"ms":1500}],["click",{"x":1366,"y":575}],["sleep",{"ms":500}],["drag",{"x":989,"y":250,"x2":451,"y2":356}],["sleep",{"ms":800}],["click",{"x":614,"y":397}],["sleep",{"ms":500}],["click",{"x":564,"y":786}],["sleep",{"ms":800}],["click",{"x":761,"y":562}],["sleep",{"ms":2000}],["screenshot",{},"'$2'-open"],["click",{"x":564,"y":785}],["sleep",{"ms":800}],["click",{"x":775,"y":562}],["sleep",{"ms":2000}],["screenshot",{},"'$2'-closed"],["packets",{"last":4,"direction":"send","contains":"m_shop"}],["packets",{"last":4,"direction":"recv","contains":"shop"}]]'
grep -c "store mode" /home/user/re/logs/$(basename $1)/WorldServer.log
