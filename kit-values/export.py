import subprocess,json
def q(s):
    o=subprocess.run(['su','postgres','-c','psql -d k -At -c "copy (select row_to_json(zz) from (%s) zz) to stdout"'%s.replace('"','\\"')],capture_output=True,text=True)
    if o.returncode: raise SystemExit(o.stderr)
    return [json.loads(l.replace('\\\\','\\')) for l in o.stdout.splitlines()]
G={}
G['I']={r['v']:list(r.values())[1:] for r in q('select "VNum" v,"LevelMinimum" l,"IsHeroic"::int h,"EquipmentSlot" s,"DamageMinimum" a,"DamageMaximum" b,"HitRate" c,"CriticalLuckRate" d,"CriticalRate" e,"CloseDefence" f,"DistanceDefence" g,"MagicDefence" i,"DefenceDodge" j,"Price" p,"ElementRate" k,"MaxElementRate" m,"Class" n,"AttackType" o,"ItemSubType" r from "Item" where "Type"=0')}
G['M']={r['v']:list(r.values())[1:] for r in q('select "NpcMonsterVNum" v,"Level" a,"Element"::int b,"AttackClass" c,"ElementRate" d,"AttackUpgrade" e,"DamageMinimum" f,"DamageMaximum" g,"Concentrate" h,"CriticalChance" i,"CriticalRate" j,"DefenceUpgrade" k,"CloseDefence" l,"DefenceDodge" m,"DistanceDefence" n,"DistanceDefenceDodge" o,"MagicDefence" p,"FireResistance" q,"WaterResistance" r,"LightResistance" s,"DarkResistance" t,"MaxHp" u,"MaxMp" w from "NpcMonster"')}
json.dump(G,open('game8.json','w'),separators=(',',':'));print(len(G['I']),len(G['M']))
