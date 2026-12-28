# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# wrun.py <compiler> <cmd.json> <out>: one capped, pinned build with user cycles and instructions counted. Env: CAP, PIN, J
import json,sys,os,subprocess,re
F=os.path.abspath(sys.argv[1]);out=os.path.abspath(sys.argv[3])
d=json.load(open(sys.argv[2])); c=d['cmd']; c[c.index('-o')+1]=out
i=next(i for i,x in enumerate(c) if '/build/ftlc' in x)
env={**os.environ,'FTLC_NOCACHE':'1','FTLC_MEMLOG':'1','FTLC_JOBS':os.environ.get('J','6')}
P=os.path.join(os.environ['QT_ROOT'],'scratch/bc/profile/perf/usr/bin/perf')
load=open('/proc/loadavg').read().split()[0]
r=subprocess.run(['systemd-run','--user','--scope','-q','-p','MemoryMax='+os.environ.get('CAP','8G'),'-p','MemorySwapMax=0',
  '/usr/bin/time','-f','WALL %e s USER %U SYS %S PEAK %M KB','taskset','-c',os.environ.get('PIN','0-7'),
  P,'stat','-x,','-e','cpu_core/instructions/u,cpu_core/cycles/u',F,'--time',*c[i+1:]],cwd=d['cwd'],env=env,capture_output=True,text=True)
print('rc',r.returncode,'load before',load,'after',open('/proc/loadavg').read().split()[0])
for l in (r.stdout+r.stderr).split('\n'):
    if 'error' in l or 'STALE' in l or 'internal' in l or re.match(r'MEM|WALL|REACH |LAZY |OPMEMO|  (lex|parse|lower|opt|write|total)',l): print(l[:300].replace('█',''))
    elif 'cpu_core/' in l: a=l.split(','); print(a[2],a[0])
