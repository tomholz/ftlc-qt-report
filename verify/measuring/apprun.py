# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# run.py <compiler> <cmd.json> <out> [perf.data] : W6-style run under cap; perf optional; env passes through
import json,sys,os,subprocess
F=os.path.abspath(sys.argv[1]);out=os.path.abspath(sys.argv[3]);pd=sys.argv[4] if len(sys.argv)>4 else None
d=json.load(open(sys.argv[2])); c=d['cmd']; c[c.index('-o')+1]=out
i=next(i for i,x in enumerate(c) if '/build/ftlc' in x)
env={**os.environ,'FTLC_NOCACHE':'1','FTLC_MEMLOG':'1','FTLC_JOBS':os.environ.get('J','6')}
P=os.environ['QT_ROOT']+'/scratch/bc/profile/perf/usr/bin/perf'
perf=[P,'record','-q','-e',os.environ.get('EV','cpu-clock:u'),*(os.environ.get('PO','-F 997').split()),'--user-callchains','--call-graph','fp','-o',os.path.abspath(pd)] if pd else []
cap=os.environ.get('CAP','12G')
pin=['taskset','-c',os.environ.get('PIN','0-7')]
if os.environ.get('STAT'): perf=[P,'stat','-e','cpu_core/instructions/u,cpu_atom/instructions/u']
r=subprocess.run(['systemd-run','--user','--scope','-q','-p','MemoryMax='+cap,'-p','MemorySwapMax=0','/usr/bin/time','-f','WALL %e s CPU %U sys %S PEAK %M KB minflt %R majflt %F',*pin,*perf,F,'--time',*os.environ.get('XF','').split(),*c[i+1:]],cwd=d['cwd'],env=env,capture_output=True,text=True)
print('rc',r.returncode); print('\n'.join((r.stdout+r.stderr).split('\n')[-int(os.environ.get("TAIL","60")):]))
