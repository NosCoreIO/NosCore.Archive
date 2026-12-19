#!/bin/bash
# Shop invite scene (PR for #4836): bl-scene.sh, map 2550 allows shops, Buddy holds 5 x item 1012 in Etc slot 0.
bash /mnt/project-files/pr-shots/social-audit/bl-scene.sh
export PGPASSWORD=password
Q() { psql -h 127.0.0.1 -U postgres -d noscore -q -c "$1"; }
Q 'update "Map" set "ShopAllowed"=true where "MapId"=2550'
Q "delete from \"InventoryItemInstance\" where \"ItemInstanceId\"::text like '0000dddd-%' or (\"CharacterId\"=2 and \"Type\"=2 and \"Slot\"=0)"
Q "delete from \"ItemInstance\" where \"Id\"::text like '0000dddd-%'"
Q "create temp table t as select * from \"ItemInstance\" where \"Discriminator\"='ItemInstance' limit 1; update t set \"Id\"='0000dddd-0000-0000-0000-000000000001',\"ItemVNum\"=1012,\"Amount\"=5,\"CharacterId\"=2; insert into \"ItemInstance\" select * from t; insert into \"InventoryItemInstance\" values ('0000dddf-0000-0000-0000-000000000001',2,'0000dddd-0000-0000-0000-000000000001',0,2)"
Q 'update "Character" set "MapX"=26,"MapY"=30 where "CharacterId"=2'
