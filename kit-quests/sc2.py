print(str(one('quest_reward_or_give_up',quest=4536))[:300]); time.sleep(.6); print(str(one('answer_dialog',yes=True))[:200]); time.sleep(2); shot(PF+'2'); 
for x in [x for x in one('packets',last=400) if re.search(r'recv (qr|lev|levelup|sayi) ',x)][-6:]: print('  ',x[:200])
one('info_confirm'); key('p'); time.sleep(2); shot(PF+'3')
