#!/bin/bash
# o.sh: orders on stdin; waits until they are done and prints what is new
cd /home/user/re; n=$(wc -c < live.txt); m="# done $RANDOM$RANDOM"; { cat; echo "$m"; } > /tmp/p
for i in $(seq ${T:-150}); do tail -c +$((n+1)) live.txt | grep -qF "$m" && break; sleep .2; done; tail -c +$((n+1)) live.txt | grep -vF "$m" | cut -c1-${W:-230}
