import subprocess,os,sys
os.chdir('/home/user/re'); n=int(sys.argv[1]); r=sys.argv[2]
def o(t): return subprocess.run(['./o.sh'],input=t+'\n',text=True,capture_output=True,env={**os.environ,'T':'400','W':'330'}).stdout
x=o('* arena')
bad=[l.split()[1][1:] for l in x.split('\n') if '!!' in l]
for b in bad: print('retry',b,o(b+' arena')[-60:])
print(o('\n'.join(f'{2*i+1} goto2 {2*i}' for i in range(n))+'\nwait 1500\n'+'\n'.join(sys.argv[3:])+f'\nadv 8\nduel {r}'))
