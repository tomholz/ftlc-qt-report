#!/usr/bin/env python3
"""cmdrun.py <name> <cmd.json> <compiler> [old=new ...] [+file ...]: run a recorded Widgets command again with another compiler and other files, capped, under both locks; then run the program."""
import sys,json,subprocess,os,time,re
P='<qt>/scratch/report/plugins'; n,j,c=sys.argv[1:4]; cmd=json.load(open(j)); i=cmd.index('0-7')+1; cmd[i]=c; cmd[-1]=out=f'{P}/work/out-{n}'
for a in sys.argv[4:]:
    if a[0]=='+': cmd.insert(len(cmd)-2,a[1:])
    else:
        x,y=a.split('=',1); k=[q for q in cmd if q.endswith(x)]; assert len(k)==1,(x,k)
        if y: cmd[cmd.index(k[0])]=y
        else: cmd.remove(k[0])
B='<qt>/scratch/bc/'; log=f'{P}/raw/{n}.txt'; wd=os.path.dirname(j)+'/build'
json.dump(cmd,open(f'{P}/work/{n}.cmd.json','w'),indent=0)
t=['flock',B+'big2.lock','flock',B+'big.lock','bash','-c','S=$(date +%s.%N); /usr/bin/time -f "peak %M KB user %U sys %S" "$@"; r=$?; echo "exit $r wall $(echo "$(date +%s.%N) - $S" | bc) s"; exit $r','x',*cmd]
with open(log,'wb') as l: r=subprocess.call(t,cwd=wd,stdout=l,stderr=l,env={**os.environ,'FTLC_NOCACHE':'1','FTLC_JOBS':'6'})
s=open(log,errors='replace').read()
for x in re.findall(r'^  (?:lex \+|parse \+|optimize|total).*? us|^exit.*|^peak.*|.*error:.*',s,re.M)[:16]: print(x[:260])
if not r:
    q=subprocess.run([out],env={**os.environ,'QT_QPA_PLATFORM':'offscreen'},capture_output=True,text=True,timeout=60); print('program exit',q.returncode); print(q.stdout); open(log,'a').write(f'program exit {q.returncode}\n{q.stdout}{q.stderr[-500:]}')
