P(){ PGPASSWORD=password psql -h localhost -U postgres noscore -qc "$1" </dev/null; }
P 'update "Character" set "HeroLevel"=60 where "CharacterId"=1'
P 'update "ItemInstance" set "HoldingVNum"=4900 where "ItemVNum"=4777 and "CharacterId"=1; update "ItemInstance" set "HoldingVNum"=349 where "ItemVNum"=990 and "CharacterId"=1'
P "insert into \"EquipmentOption\"(\"Id\",\"Level\",\"Type\",\"Value\",\"Position\",\"IsLocked\",\"WearableInstanceId\") select gen_random_uuid(),l,t,v,0,false,\"Id\" from \"ItemInstance\", (values (1,1,82),(1,16,56)) x(l,t,v) where \"CharacterId\"=1 and \"ItemVNum\"=565"
