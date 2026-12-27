Q() { psql -h 127.0.0.1 -U postgres -d noscore -q -c "$1"; }
Q "update \"Character\" set \"HeroLevel\"=80,\"HeroXp\"=0 where \"CharacterId\"=1"
Q "delete from \"MapNpc\" where \"MapNpcId\" in (990301,990302)"
Q "insert into \"MapNpc\" (\"MapNpcId\",\"Dialog\",\"Effect\",\"EffectDelay\",\"IsDisabled\",\"IsMoving\",\"IsSitting\",\"MapId\",\"MapX\",\"MapY\",\"VNum\",\"Direction\") values (990301,4,0,0,false,false,false,2550,17,31,3363,2),(990302,526,0,0,false,false,false,2550,23,31,2621,2)"
Q "insert into \"CharacterQuest\" (\"Id\",\"CharacterId\",\"QuestId\") values ('45360000-0000-0000-0000-000000001595',1,4536)"
Q "insert into \"CharacterQuest\" (\"Id\",\"CharacterId\",\"QuestId\",\"CompletedOn\") values ('75430000-0000-0000-0000-000000001595',1,7543,now()-interval '3 days')"
Q "update \"Quest\" set \"IsDaily\"=${DAILY:-true} where \"QuestId\" between 7542 and 7546"
