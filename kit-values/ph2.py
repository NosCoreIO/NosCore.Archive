from pl import *
T=sys.argv[1]; new()
step('click',{'x':131,'y':218}); time.sleep(1.2)
for x,y in ((1585,643),(1365,686),(1453,686)):
    step('click',{'x':x,'y':y,'double':True}); time.sleep(1.8)
    for _ in range(2):
        d=step('dialogs')
        if d: print(d[0]['text']); step('answer_dialog',{'yes':True}); time.sleep(1)
show('wear',30,w=140); time.sleep(.5); S(T+'_worn')
