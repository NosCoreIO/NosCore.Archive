def B(x,w=1.2): open('/home/user/re/bots/bot-Buddy.in','w').write(x+'\n'); time.sleep(w)
def bl(n=6):
    for l in [l for l in open('/home/user/re/bots/bot-Buddy.log') if not re.search(r'<< (stat|mv|in|eff|cond|st|su|pst|gp|at|say) ',l)][-n:]: print('  B',l.strip()[:200])
one('info_confirm'); one('answer_dialog',yes=False)
B('req_exc 1 1'); shot('t0'); print(one('dialogs'))
B('u_i 1 2 1 0 0 0'); bl(4); B('#u_i^1^2^1^0^1',1.5); bl(6)
one('answer_dialog',yes=True)
for k in range(3): time.sleep(.8); shot('t%d'%(k+1))
last(40,8); print(one('dialogs')); bl(3); grid(['t0','t1','t2','t3'],w=900)
