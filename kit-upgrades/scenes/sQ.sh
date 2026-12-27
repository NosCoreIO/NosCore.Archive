P(){ psql -h 127.0.0.1 -U postgres noscore -qc "$1"; }
P "insert into \"EquipmentOption\"(\"Id\",\"Level\",\"Type\",\"Value\",\"Position\",\"IsLocked\",\"WearableInstanceId\") select gen_random_uuid(),l,t,v,0,false,\"Id\" from \"ItemInstance\", (values (1,1,82),(1,16,56),(2,11,14),(3,24,700)) x(l,t,v) where \"CharacterId\"=1 and \"ItemVNum\" in (${OPTS:-0}) and \"Upgrade\">0"
P "update \"ItemInstance\" set \"ShellRarity\"=7,\"BoundCharacterId\"=1 where \"CharacterId\"=1 and \"ItemVNum\" in (${OPTS:-0}) and \"Upgrade\">0"
P "update \"ItemInstance\" set \"Runes\"='[{\"Type\":1,\"Level\":3,\"IsNewest\":false},{\"Type\":8,\"Level\":4,\"IsNewest\":true}]' where \"CharacterId\"=1 and \"ItemVNum\" in (${OPTS:-0}) and \"Upgrade\">0"
P 'update "Character" set "HeroLevel"=60 where "CharacterId"=1'
P "update \"ItemInstance\" set \"Upgrade\"=15,\"SpLevel\"=60 where \"CharacterId\"=1 and \"ItemVNum\"=902"
P "delete from \"RecipeItem\" where \"RecipeId\" in (select \"RecipeId\" from \"Recipe\" where \"ItemVNum\"=999 and \"ScrollVNum\" is not null); delete from \"Recipe\" where \"ItemVNum\"=999 and \"ScrollVNum\" is not null"
