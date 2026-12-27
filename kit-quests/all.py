one('interact',id=990301,kind='npc'); time.sleep(2)
exec(open('sc2.py').read().split("one('info_confirm')")[0]); one('close_talk'); time.sleep(.5); one('interact',id=990302,kind='npc'); time.sleep(1); one('close_talk'); time.sleep(.5); key('p'); time.sleep(1.5); shot(PF+'8')
