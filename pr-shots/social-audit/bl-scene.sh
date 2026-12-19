#!/bin/bash
# Blacklist scenes (PR 4818). Tester (id 1) and Buddy (id 2, account "test") on Chicken Farm Path, no relations,
# no family. FULL=1 adds 50 blocked filler characters (900001-900050) to Tester's blacklist.
export PGPASSWORD=password
Q() { psql -h 127.0.0.1 -U postgres -d noscore -q -c "$1"; }
bash /home/user/re/scripts/reset-tester.sh 2550 20 33 >/dev/null
Q "update \"Character\" set \"MapId\"=2550,\"MapX\"=22,\"MapY\"=33 where \"CharacterId\"=2"
Q "delete from \"FamilyCharacter\" where \"CharacterId\" in (1,2)"
Q "delete from \"CharacterRelation\" where \"CharacterId\" in (1,2) or \"RelatedCharacterId\" in (1,2) or \"RelatedCharacterId\">900000"
Q "delete from \"Character\" where \"CharacterId\">900000"
if [ "$FULL" = 1 ]; then
  for i in $(seq 1 50); do Q "create temp table t as select * from \"Character\" where \"CharacterId\"=2; update t set \"CharacterId\"=$((900000+i)),\"Name\"='Filler$i',\"Slot\"=3; insert into \"Character\" select * from t;"; done
  Q "insert into \"CharacterRelation\" select gen_random_uuid(),1,900000+g,-1 from generate_series(1,50) g"
fi
