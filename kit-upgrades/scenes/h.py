import psycopg2
SK=r'c_close|f_stash_end|bp_close|pulse|ncif|(recv|send) (st|mv|cond|stat|eff|eff_g|dir|walk|say_p|rest|in|out|pst|rc|guri 2|ptctl|bf|act6|say|c_info|ptctl) '
_m=[None]
def mark():
    p=one('packets',last=4000); _m[0]=len(p) if isinstance(p,list) else 0; return p
def new(k=60,skip=SK):
    p=one('packets',last=k)
    for x in p:
        if not re.search(skip,x): print('  ',x[:230])
def inv():
    i=one('inventory'); return i
def bag(x0,col,row,y0=357): return x0+44*col, y0+43*row
def drag(a,b): return one('drag',x=a[0],y=a[1],x2=b[0],y2=b[1])
def dl(yes=True):
    d=one('dialogs')
    if d and str(d) not in('[]','None'): print('  DLG',str(d)[:300]); 
    r=one('answer_dialog',yes=yes); return r
def crop(n,box,s=1):
    from PIL import Image
    i=Image.open(f'/home/user/re/shots/{n}.png').crop(box); i=i.resize((int(i.width*s),int(i.height*s))); i.save(f'/home/user/re/shots/{n}c.png')
SK2=SK[:-2]+r'|in|ct|su|cancel|get|drop|gp|say) '
def last(k=2500,n=25,skip=SK2):
    p=[x for x in one('packets',last=k) if not re.search(skip,x)]
    for x in p[-n:]: print('  ',x[:230])
def up(cell,btn=(552,582),slot=(620,385),w=5,yes=True):
    drag(bag(1018,*cell),slot); time.sleep(.6); click(*btn); time.sleep(.8); dl(yes); time.sleep(w)
def shop(id,n=None):
    r=one('interact',id=id,kind='npc'); time.sleep(1.2)
    t=one('client_state',radius=1); 
    if n is not None: print(str(one('talk_choose',index=n))[:200]); time.sleep(1.2)
def grid(ns,out='g',w=840):
    from PIL import Image
    h=w*1050//1680; c=2; a=Image.new('RGB',(w*c,h*((len(ns)+1)//2)))
    for k,n in enumerate(ns): a.paste(Image.open(f'/home/user/re/shots/{n}.png').convert('RGB').resize((w,h)),(k%c*w,k//c*h))
    a.save(f'/home/user/re/shots/{out}.png')
def useon(v,col,row,tag=None): # needs the bag open
    one('info_confirm'); time.sleep(.5); one('use_item',vnum=v); time.sleep(.6); click(*bag(1140,col,row)); time.sleep(1.5); print('--',v,tag); dl(); time.sleep(1.5); last(300,6); 
    if tag: shot(tag)
def opn(n,tab=None):
    one('info_confirm'); key('Escape'); time.sleep(.5); one('interact',id=n,kind='npc'); time.sleep(1)
    if 'Use Shop' in str(one('dialogs')): one('talk_choose',index=1)
    time.sleep(1.2)
    if tab: click(*tab); time.sleep(.8); click(*tab); time.sleep(.8)
def fq(v,slot,n=1,tag=None,btn=(551,561),w=6):
    one('info_confirm'); one('use_item',vnum=v); time.sleep(2); mark(); drag((998+44*slot[0],357+43*slot[1]),(621,351)); time.sleep(1.2)
    if tag: shot(tag+'a')
    click(*btn); time.sleep(1.2); dl(); time.sleep(w); p=one('packets',last=60)
    i=max([k for k,x in enumerate(p) if x.startswith('send up_gr') or x.startswith('recv wopen')] or [0])
    for x in p[i:]:
        if not re.search(SK2,x): print('  ',x[:200])
    if tag: shot(tag)
