# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# objs.py <compiler> <outdir> <new cmd.json>: compile the 144 precompiled files of the Widgets command with this compiler, write a command that uses them
import sys,json,subprocess,os,shlex,re,concurrent.futures as cf
Q=os.environ['QT_ROOT']; cc,O=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]); os.makedirs(O,exist_ok=True)
d=json.load(open(Q+'/scratch/cache/w6.json')); B=d['cwd']
C={}
for e in json.loads(subprocess.run(['ninja','-t','compdb'],cwd=B,capture_output=True,text=True).stdout):
    m=re.search(r'\s-o (\S*CMakeFiles/\S+)',e['command']);  
    if m: C[m[1]]=(e['file'],shlex.split(e['command'])[1:])
objs=[x for x in d['cmd'] if x.endswith('.o')]
def one(a):
    i,o=a; k=o.split('/onecmd-cache/')[1].split('/',1)[1]; f,args=C[k]; n=f'{O}/{i}_{os.path.basename(o)}'; b=[];j=0
    while j<len(args):
        if args[j] in('-MF','-MT','-o'): j+=2; continue
        if args[j]!='-MD': b.append(args[j])
        j+=1
    r=subprocess.run([cc,*b,'-w','-o',n],cwd=B,capture_output=True,text=True,env={**os.environ,'FTLC_JOBS':'1','FTLC_NOCACHE':'1'}); return o,n,f,r.returncode,r.stderr
with cf.ThreadPoolExecutor(4) as ex: R=list(ex.map(one,enumerate(objs)))
from collections import Counter
print(len(R),'files',Counter(os.path.splitext(x[2])[1] for x in R),'fail',sum(x[3]!=0 for x in R))
for x in R:
    if x[3]: print(x[2].replace(Q,''),x[4][:300])
m={x[0]:x[1] for x in R}; d['cmd']=[m.get(x,x) for x in d['cmd']]; json.dump(d,open(sys.argv[3],'w'))
