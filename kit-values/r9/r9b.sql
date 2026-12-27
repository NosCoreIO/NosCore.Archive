\i r9.sql
delete from "Mail"; delete from "InventoryItemInstance" where "CharacterId"=2; delete from "ItemInstance" where "CharacterId"=2; delete from "Miniland" where "OwnerId" in (1,2); delete from "Character" where "CharacterId"=2;
create temp table t as select * from "Character" where "CharacterId"=1; update t set "CharacterId"=2,"AccountId"=2,"Name"='Buddy',"MapId"=1,"MapX"=80,"MapY"=116; insert into "Character" select * from t;
insert into "CharacterRelation" values (gen_random_uuid(),1,2,0),(gen_random_uuid(),2,1,0);
