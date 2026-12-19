#!/bin/bash
# Bazaar fee scene (PR for #4844): Tester on Chicken Farm Path with 0 gold, 5 x item 1012 in Etc slot 0,
# and a NosBazaar NPC copy (MapNpc 90305 at 23,34).
export PGPASSWORD=password
Q() { psql -h 127.0.0.1 -U postgres -d noscore -q -c "$1"; }
bash /home/user/re/scripts/reset-tester.sh 2550 20 33 >/dev/null
Q 'update "Character" set "Gold"=0 where "CharacterId"=1'
Q "delete from \"MapNpc\" where \"MapNpcId\"=90305"
Q "create temp table n as select * from \"MapNpc\" where \"MapNpcId\"=8209; update n set \"MapNpcId\"=90305,\"MapId\"=2550,\"MapX\"=23,\"MapY\"=34,\"IsMoving\"=false; insert into \"MapNpc\" select * from n"
Q "delete from \"InventoryItemInstance\" where \"ItemInstanceId\"::text like '0000eeee-%' or (\"CharacterId\"=1 and \"Type\"=2 and \"Slot\"=0)"
Q "delete from \"ItemInstance\" where \"Id\"::text like '0000eeee-%'"
Q "create temp table t as select * from \"ItemInstance\" where \"Discriminator\"='ItemInstance' limit 1; update t set \"Id\"='0000eeee-0000-0000-0000-000000000001',\"ItemVNum\"=1012,\"Amount\"=5,\"CharacterId\"=1; insert into \"ItemInstance\" select * from t; insert into \"InventoryItemInstance\" values ('0000eeef-0000-0000-0000-000000000001',1,'0000eeee-0000-0000-0000-000000000001',0,2)"
