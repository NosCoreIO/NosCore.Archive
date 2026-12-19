#!/bin/bash
# usage: max-shots.sh <checkout> <prefix> : Tester drags a +13 Wooden Stick into Teoman's upgrade window and confirms
pkill -f repl.mjs; pkill -f chrom; for f in /home/user/re/pids/*.pid; do [ -f $f ] && { p=$(cat $f); kill $p 2>/dev/null; while kill -0 $p 2>/dev/null; do sleep 0.5; done; rm -f $f; }; done
bash /mnt/project-files/pr-shots/upgrade-audit/up-scene.sh >/dev/null 2>&1
bash /home/user/re/scripts/up.sh $1 >/dev/null
R() { curl -s -X POST 127.0.0.1:9555 -d "$1" | cut -c1-900; }
R '[["client_open",{}],["enter_world",{}],["sleep",{"ms":6000}],["interact",{"id":990301,"kind":"npc"}],["sleep",{"ms":3000}],["talk_choose",{"index":0}],["sleep",{"ms":3000}],["click",{"x":320,"y":555}],["sleep",{"ms":2000}],["drag",{"x":1073,"y":277,"x2":550,"y2":320}],["sleep",{"ms":2000}],["click",{"x":554,"y":609}],["sleep",{"ms":2000}],["click",{"x":775,"y":562}],["sleep",{"ms":1500}],["screenshot",{},"'$2'"],["packets",{"last":2,"direction":"send"}],["packets",{"last":4,"direction":"recv"}]]'
