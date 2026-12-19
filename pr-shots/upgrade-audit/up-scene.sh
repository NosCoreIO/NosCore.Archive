#!/bin/sh
# Max upgrade scene: Tester holds a Wooden Stick at +${UPG:-13} (EQUIP slot 0), materials, 10M gold; Teoman copy 990301 at (23,34) on map 2550.
. /mnt/project-files/pr-shots/4566/items.sh
bash /home/user/re/scripts/reset-tester.sh 2550 20 33 >/dev/null
reset_items
seed_item 69000000-0000-0000-0000-000000000001 ${VNUM:-1} 1 WearableInstance; place 69000000-0000-0000-0000-000000000001 0 0
$Q -c "update \"ItemInstance\" set \"Upgrade\"=${UPG:-13},\"Rare\"=${RARE:-0} where \"Id\"='69000000-0000-0000-0000-000000000001'"
seed_item 69000000-0000-0000-0001-000000001014 1014 900 ItemInstance; place 69000000-0000-0000-0001-000000001014 0 1
seed_item 69000000-0000-0000-0001-000000001015 1015 50 ItemInstance; place 69000000-0000-0000-0001-000000001015 1 1
seed_item 69000000-0000-0000-0001-000000001016 1016 50 ItemInstance; place 69000000-0000-0000-0001-000000001016 2 1
seed_item 69000000-0000-0000-0001-000000002774 2774 50 ItemInstance; place 69000000-0000-0000-0001-000000002774 3 1
seed_item 69000000-0000-0000-0001-000000002748 2748 50 ItemInstance; place 69000000-0000-0000-0001-000000002748 4 1
$Q -c "update \"Character\" set \"Gold\"=10000000,\"Level\"=50 where \"CharacterId\"=1"
npc 1 301 ${SHOPTYPE:-3}
