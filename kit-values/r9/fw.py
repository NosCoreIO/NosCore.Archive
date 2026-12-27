from PIL import Image
a=Image.new("RGB",(1400,560))
for n,x in ((0,1365),(1,1409),(2,1452),(3,1496)):
    key("i"); time.sleep(1.2)
    if len(sys.argv)>9: pass
    one("click",x=x,y=600,button="right"); time.sleep(1.5); shot("f%d"%n); crop("f%d"%n,(1330,490,1680,1050),1)
    a.paste(Image.open(f"/home/user/re/shots/f{n}c.png").convert("RGB"),(350*n,0))
    key("Escape"); time.sleep(.6); key("Escape"); time.sleep(.6)
    
print([p for p in one("packets",last=300) if "e_info" in p][-4:])
a.save("/home/user/re/shots/g.png")
