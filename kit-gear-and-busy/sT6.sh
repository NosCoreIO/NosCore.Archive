export PGPASSWORD=password; psql -h 127.0.0.1 -U postgres -d noscore -v ON_ERROR_STOP=1 -q <<'S'
update "Map" set "ShopAllowed"=true where "MapId"=2550;
delete from "InventoryItemInstance" where "CharacterId"=2; delete from "ItemInstance" where "CharacterId"=2; delete from "CharacterSkill" where "CharacterId"=2; delete from "CharacterQuest" where "CharacterId"=2; delete from "Miniland" where "OwnerId"=2; delete from "Character" where "CharacterId"=2;
create temp table c as select * from "Character" where "CharacterId"=1;
update c set "CharacterId"=2,"AccountId"=2,"Name"='Buddy',"MapX"=22,"MapY"=33;
insert into "Character" select * from c;
insert into "ItemInstance"("Id","Amount","CharacterId","Design","DurabilityPoint","ItemVNum","Upgrade","Rare","Discriminator") values ('69000000-0000-0000-0000-000000000001',5,2,0,0,1127,0,0,'ItemInstance');
insert into "InventoryItemInstance"("Id","CharacterId","ItemInstanceId","Slot","Type") values ('69000000-0000-0000-0000-000000000001',2,'69000000-0000-0000-0000-000000000001',0,1);
S
