#!/usr/bin/env python3
# fq.py <name> <cmd...>: run one command of the fork inside the no-network box (forkbuild/box.sh), on E-cores under a memory cap (scripts/lim),
# and record wall, CPU and memory of all its processes -> raw/fq-<name>.json, output -> raw/fq-<name>.txt.  env: CAP (9G), PIN (12-23)
import json,os,subprocess,sys,threading,time
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B=os.path.realpath(H+'/../../forkbuild'); name,cmd=sys.argv[1],sys.argv[2:]
if 'INNER' not in os.environ:
    os.environ['INNER']='1'; sys.exit(subprocess.call([H+'/scripts/lim','python3',*sys.argv]))
cg='/sys/fs/cgroup'+open('/proc/self/cgroup').read().split('0::')[1].split('\n')[0]; rd=lambda f: open(cg+'/'+f).read(); st=lambda f: dict(l.split() for l in rd(f).splitlines())
Q='<qt>/scratch/report'; env={**os.environ,'BOX_RO':os.environ.get('RO','')}
PERF=['<qt>/scratch/bc/profile/perf/usr/bin/perf','record','-q','-e',os.environ.get('PEV','cpu-clock:u'),*(['-c',os.environ.get('PC','1')] if os.environ.get('PEV') else ['-F',os.environ.get('PF','5000')]),'--user-callchains','--call-graph','fp','-o',os.environ['PERFOUT']] if os.environ.get('PERFOUT') else []
if os.environ.get('PSTAT'): PERF=['<qt>/scratch/bc/profile/perf/usr/bin/perf','stat','-e',os.environ.get('PSEV','cycles:u,instructions:u,cache-misses:u,task-clock'),'-o',os.environ['PSTAT']]
peak=[0]; stop=[0]; TL=[]
def w():
    k=0; last=None
    while not stop[0]:
        peak[0]=max(peak[0],int(st('memory.stat')['anon'])); time.sleep(.02); k+=1
        if k%10==0:
            c=st('cpu.stat'); now=(time.monotonic(),int(c['user_usec']),int(c['system_usec']))
            if last: dt=now[0]-last[0]; TL.append((round((now[1]-last[1])/1e6/dt,1),round((now[2]-last[2])/1e6/dt,1)))
            last=now
t=threading.Thread(target=w); t.start(); c0=st('cpu.stat'); t0=time.monotonic()
with open(f'{H}/raw/fq-{name}.txt','w') as l: rc=subprocess.run([*PERF,B+'/box.sh',*cmd],cwd=os.environ.get('CWD',B+'/quest5'),env=env,stdout=l,stderr=l).returncode
wall=time.monotonic()-t0; c1=st('cpu.stat'); stop[0]=1; t.join(); d=lambda k:(int(c1[k])-int(c0[k]))/1e6
o=dict(name=name,rc=rc,wall=round(wall,3),cpu=round(d('usage_usec'),1),user=round(d('user_usec'),1),sys=round(d('system_usec'),1),anon_peak_GiB=round(peak[0]/2**30,2),memory_peak_GiB=round(int(rd('memory.peak'))/2**30,2),oom_kill=st('memory.events')['oom_kill'],cmd=cmd[:5])
o['busy_cores_user_sys_per_0.2s']=TL; json.dump(o,open(f'{H}/raw/fq-{name}.json','w')); del o['busy_cores_user_sys_per_0.2s']; print(json.dumps(o))
if os.environ.get('TL'): print('busy cores per 0.2 s (user+sys):',' '.join('%.0f'%(u+s) for u,s in TL)); print('of which sys:',' '.join('%.0f'%s for u,s in TL))
