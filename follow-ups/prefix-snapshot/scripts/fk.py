# fk.py <name> <cmd...>: run one command inside the no-network box (forkbuild/box.sh) under one cgroup; wall, CPU and memory of all its processes -> raw/fk-<name>.json, output -> raw/fk-<name>.txt
# env: CAP (default 12G), CPUS (default 0-23), RO (extra read-only folders), CWD (default forkbuild/agent)
import json,os,subprocess,sys,threading,time
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B='<qt>/scratch/forkbuild'; name,cmd=sys.argv[1],sys.argv[2:]
if 'INNER' not in os.environ:
    os.environ['INNER']='1'; sys.exit(subprocess.call(['systemd-run','--user','--scope','-q','-p','MemoryMax='+os.environ.get('CAP','12G'),'-p','MemorySwapMax=0','taskset','-c',os.environ.get('CPUS','0-23'),'python3',*sys.argv]))
cg='/sys/fs/cgroup'+open('/proc/self/cgroup').read().split('0::')[1].split('\n')[0]; rd=lambda f: open(cg+'/'+f).read(); st=lambda f: dict(l.split() for l in rd(f).splitlines())
Q='<qt>/scratch/report'; env={**os.environ,'BOX_RO':f'{Q}/v050base/work/base/build {Q}/v050all/work/n/pack/build '+os.environ.get('RO','')}
peak=[0]; stop=[0]
def w():
    while not stop[0]: peak[0]=max(peak[0],int(st('memory.stat')['anon'])); time.sleep(.02)
t=threading.Thread(target=w); t.start(); c0=int(st('cpu.stat')['usage_usec']); t0=time.monotonic()
try:
    with open(f'{H}/raw/fk-{name}.txt','w') as l: rc=subprocess.run([B+'/box.sh',*cmd],cwd=os.environ.get('CWD',B+'/agent'),env=env,stdout=l,stderr=l).returncode
except BaseException:
    stop[0]=1; raise
wall=time.monotonic()-t0; cpu=(int(st('cpu.stat')['usage_usec'])-c0)/1e6; stop[0]=1; t.join()
o=dict(name=name,rc=rc,wall=round(wall,3),cpu=round(cpu,1),anon_peak_GiB=round(peak[0]/2**30,2),memory_peak_GiB=round(int(rd('memory.peak'))/2**30,2),oom_kill=st('memory.events')['oom_kill'],cmd=cmd[:6])
json.dump(o,open(f'{H}/raw/fk-{name}.json','w')); print(json.dumps(o))
