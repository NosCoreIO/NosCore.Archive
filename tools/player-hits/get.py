import os,sys,subprocess,urllib.request
W=os.path.dirname(os.path.abspath(__file__))+'/'
if not os.path.exists(W+'dat/Skill.dat'):
    os.makedirs(W+'dat',exist_ok=True)
    h='0954545fd2cce8e7561fc03abb7abcd935c5acaf'
    urllib.request.urlretrieve(f'http://patches.gameforge.com/{h[:2]}/{h}/{h}-18523615',W+'dat/g.nos')
    import hashlib; assert hashlib.sha1(open(W+'dat/g.nos','rb').read()).hexdigest()==h
    subprocess.check_call([sys.executable,W+'nosx.py',W+'dat/g.nos',W+'dat'])
