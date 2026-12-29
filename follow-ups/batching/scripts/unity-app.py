# unity-app.py <n> <command file in> <out prefix>: a command file in which Qt's own sources are replaced by unity files of n (unity.py's rules)
import json,os,subprocess,sys
n,C,P=sys.argv[1:4]; alone=sys.argv[4:]; c=json.load(open(C)); L=isinstance(c,list); cmd=c if L else c['cmd']
src=c['src'] if not L else [x for x in cmd[cmd.index('--time'):cmd.index('-o')] if x[0]=='/' and x.endswith(('.cpp','.cc','.c'))]
open(P+'.in','w').write('\n'.join(src)); print(subprocess.run(['python3',os.path.dirname(os.path.abspath(__file__))+'/unity.py',n,P+'-files',P+'.in',P+'.src',*alone],capture_output=True,text=True,check=True).stdout.strip())
new=open(P+'.src').read().split('\n'); s=set(src); i=next(k for k,x in enumerate(cmd) if x in s); d=[x for x in cmd if x not in s]; d[i:i]=new
json.dump(d if L else {**c,'src':new,'cmd':d},open(P+'.json','w'))
