# gear.py [indices]: writes gear.sql for pairs of bots: <attacker extras> against <victim extras>
import json,sys
W,A,F=401,4851,4129   # sword, armour, fire fairy
# extras: wear {slot:vnum}, title, opts {slot:{type:value}}, runes {slot:[(type,level)]}; a = attacker, v = victim
P=[('baseline',{},{}),
('title attack 10%',dict(title=13010),{}),('hat costume attack 5%',dict(wear={14:4231}),{}),('costume attack 5% speed',dict(wear={13:4528}),{}),
('costume defence 5%',{},dict(wear={13:951})),('weapon skin attack 3%',dict(wear={15:4594}),{}),('weapon skin pvp 2%',dict(wear={15:4281}),{}),
('costume pvp taken 5%',{},dict(wear={13:8517})),('costume defence% 5',{},dict(wear={13:4596})),('costume 90% 3% less',{},dict(wear={13:4077})),
('costume fire +10%',dict(wear={13:4408}),{}),('hat all elements +10%',dict(wear={14:4598}),{}),('costume fire resist 25%',{},dict(wear={13:4408})),
('wings fairy element 5',dict(wear={16:4600}),{}),('wings 10%: fairy +40',dict(wear={16:4530}),{}),('wings 25%: fire -10%',{},dict(wear={16:8567})),
('amulet damage taken 10%',{},dict(wear={11:184})),('hat elements +3',dict(wear={14:4256}),{}),('hat resist 3',{},dict(wear={14:4252})),
('fairy vs angel 10%',dict(fairy=4709,vf=1),{}),('fairy vs angel, demon foe',dict(fairy=4709,vf=2),{}),('fairy atk opts',dict(opts={10:{17:100}}),{}),('fairy atk%',dict(opts={10:{15:10}}),{}),
('fairy element 10',dict(opts={10:{14:10}}),{}),('fairy pvp atk 10',dict(opts={10:{20:10}}),{}),('fairy pvp foe res 20',dict(opts={10:{19:20}}),dict(opts={1:{28:50}})),('foe res 50 only',{},dict(opts={1:{28:50}})),
('fairy pvp taken 10',{},dict(opts={10:{10:10}})),('fairy def 100',{},dict(opts={10:{6:100}})),('fairy def% 10',{},dict(opts={10:{11:10}})),('fairy resist 10',{},dict(opts={10:{12:10}})),
('crit 100 base',dict(crit=1),{}),('crit, cellon -20',dict(crit=1),dict(wear={6:517},opts={6:{5:20}})),('crit, fairy crit dmg +20',dict(crit=1,opts={10:{7:20}}),{}),('crit, fairy taken -20',dict(crit=1),dict(opts={10:{4:20}})),
('fairy crit chance 50',dict(opts={10:{16:50}}),{}),('crit 100, taken chance -50',dict(crit=1),dict(opts={10:{5:50}}))]
sel=[int(i) for i in sys.argv[1].split(',')] if len(sys.argv)>1 and sys.argv[1] else range(len(P))
P=[P[i] for i in sel]
sql=['update "Skill" set "Cooldown"=5,"MpCost"=0,"CastTime"=0,"Element"=1 where "SkillVNum"=226;','delete from "BCard" where "SkillVNum"=226;',
 'update "Item" set "DamageMinimum"=1500,"DamageMaximum"=1500,"CriticalLuckRate"=0,"CriticalRate"=100,"HitRate"=5000 where "VNum"=401;',
 'update "Item" set "CloseDefence"=300,"DefenceDodge"=0 where "VNum"=4851;','delete from "BCard" where "ItemVNum" in (401,4851,4129,517);',
 'delete from "Title" where "CharacterId">=3000;']
k=0
def wear(ch,slot,vn):
    global k; k+=1; g=f'6a000000-0000-0000-0000-{k:012d}'
    sql.append(f'insert into "ItemInstance"("Id","Amount","CharacterId","Design","DurabilityPoint","ItemVNum","Upgrade","Rare","Discriminator","BoundCharacterId") values (\'{g}\',1,{ch},0,0,{vn},0,0,\'WearableInstance\',{ch});insert into "InventoryItemInstance"("Id","CharacterId","ItemInstanceId","Slot","Type") values (\'{g}\',{ch},\'{g}\',{slot},8);')
def side(ch,c):
    for s,vn in c.get('wear',{}).items(): wear(ch,s,vn)
    if 'fairy' in c: sql.append(f'update "ItemInstance" set "ItemVNum"={c["fairy"]} where "CharacterId"={ch} and "ItemVNum"={F};')
    if 'title' in c: sql.append(f'insert into "Title"("Id","CharacterId","Active","Visible","TitleType") values (gen_random_uuid(),{ch},true,true,{c["title"]});')
    if 'crit' in c: sql.append(f'update "ItemInstance" set "CriticalLuckRate"=100 where "CharacterId"={ch} and "ItemVNum"={W};')
    for s,d in c.get('opts',{}).items():
        for p,(t,v) in enumerate(d.items()): sql.append(f'insert into "EquipmentOption"("Id","Level","Type","Value","Position","IsLocked","WearableInstanceId") select gen_random_uuid(),1,{t},{v},{p},false,"ItemInstanceId" from "InventoryItemInstance" where "CharacterId"={ch} and "Type"=8 and "Slot"={s};')
fac=[]
for i,(nm,a,v) in enumerate(P):
    side(3000+2*i,a); side(3001+2*i,v)
    f=a.get('vf',2); fac.append(f'update "Character" set "Faction"={3-f} where "CharacterId"={3000+2*i};update "Character" set "Faction"={f} where "CharacterId"={3001+2*i};')
sql.append('update "ItemInstance" set "ShellRarity"=7,"BoundCharacterId"="CharacterId" where "CharacterId">=3000 and "ItemVNum" not in (0);')
open('gear.sql','w').write('\n'.join(sql+fac)); json.dump([p[0] for p in P],open('gear.names','w'))
