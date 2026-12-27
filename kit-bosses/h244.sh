# usage: h244.sh <checkout> <prefix>: Tester without armour, monster 244 beside it casting fire skill 431 often
cd /home/user/re; . ./env.sh; export SCENE="2550 20 10" CLASS=1 LV=57 JOB=50 HP=30000 MP=1000 SPS=" " GEAR="1:0:0:0"
export EXTRA='PGPASSWORD=password psql -h 127.0.0.1 -U postgres -d noscore -qc "update \"NpcMonsterSkill\" set \"Rate\"=100 where \"NpcMonsterVNum\"=244; update \"Skill\" set \"Cooldown\"=15,\"MpCost\"=0 where \"SkillVNum\"=431; delete from \"MapMonster\" where \"MapId\"=2550; update \"NpcMonster\" set \"IsHostile\"=true,\"NoticeRange\"=10 where \"NpcMonsterVNum\"=244; insert into \"MapMonster\" (\"MapMonsterId\",\"IsDisabled\",\"MapId\",\"MapX\",\"MapY\",\"VNum\",\"Direction\") values (990400,false,2550,21,31,244,2)"'
bash md_up2.sh $1 > up-$2.log 2>&1; tail -n 1 up-$2.log
bash s.sh '[["enter_world"]]' | tail -c 200
