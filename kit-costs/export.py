import subprocess,json
def q(s):
    o=subprocess.run(['su','postgres','-c','psql -d k -At -c "copy (select row_to_json(zz) from (%s) zz) to stdout"'%s.replace('"','\\"')],capture_output=True,text=True)
    if o.returncode: raise SystemExit(o.stderr)
    o=o.stdout
    return [json.loads(l.replace('\\\\','\\')) for l in o.splitlines()]
G={}
G['S']={r['v']:[r['m'],r['c'],r['k'],r['w'],r['cd'],r['l'],r['h'],r['ct'],r['u'],r['ut']] for r in q('select "SkillVNum" v,"MpCost" m,"Class" c,"Kind" k,"UsesSecondaryWeapon"::int w,"Cooldown" cd,"LevelMinimum" l,"HitType" h,"CastId" ct,"UpgradeSkill" u,"UpgradeType" ut from "Skill"')}
G['C']={r['c']:[r['l'],r['b'],r['k'],r['g']] for r in q('select "CardId" c,"Level" l,"BuffType" b,"Kind" k,"GroupId" g from "Card"')}
G['M']={r['v']:r['l'] for r in q('select "NpcMonsterVNum" v,"Level" l from "NpcMonster"')}
G['I']={r['v']:r['e'] for r in q('select distinct i."VNum" v,"EquipmentSlot" e from "Item" i join "BCard" b on b."ItemVNum"=i."VNum" where i."Type"=0')}
L='"Type"::int*100+"SubType"::int as e,"FirstData" as f,"SecondData" as s,"ThirdData" as t,"AppliesToCaster"::int as a,"Recipient" as r,"Chance" as c,"IsLevelScaled"::int+2*"IsLevelDivided"::int as x'
for n,c in(('BS','SkillVNum'),('BI','ItemVNum'),('BC','CardId'),('BM','NpcMonsterVNum')):
    d={}
    for r in q('select "%s" v,%s from "BCard" where "%s" is not null'%(c,L,c)): d.setdefault(r['v'],[]).append([r[k] for k in 'efstarcx'])
    G[n]=d
G['X']=[r['v'] for r in q('select "NpcMonsterVNum" v from "NpcMonster" where "CantDebuff"')]
json.dump(G,open('game.json','w'),separators=(',',':'))
print({k:len(v) for k,v in G.items()})
