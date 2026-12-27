from pl import *
T=sys.argv[1]
step('press_key',{'key':'KeyP'}); time.sleep(1.2)
step('click',{'x':229,'y':174}); time.sleep(1.2)
step('press_key',{'key':'KeyI'}); time.sleep(1.5); S(T+'_win')
