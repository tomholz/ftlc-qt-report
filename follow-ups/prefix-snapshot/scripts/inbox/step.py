# step.py <label> <jsonl file> <cmd...>  (inside the box, under the cgroup of fk.py): run one command and append one line of JSON:
# wall, CPU time of every process of the cgroup during the command (also a resident snapshot's children), anonymous memory of the cgroup
# before the command and at its peak (sampled every 5 ms), and the last lines of the command's output.
import json,os,subprocess,sys,threading,time
label,out,cmd=sys.argv[1],sys.argv[2],sys.argv[3:]
cg='/sys/fs/cgroup'+open('/proc/self/cgroup').read().split('0::')[1].split('\n')[0]
st=lambda f: dict(l.split() for l in open(cg+'/'+f).read().splitlines())
anon=lambda: int(st('memory.stat')['anon'])
base=anon(); peak=[base]; stop=[0]
def w():
    while not stop[0]: peak[0]=max(peak[0],anon()); time.sleep(.005)
t=threading.Thread(target=w); t.start(); c0=int(st('cpu.stat')['usage_usec']); t0=time.monotonic()
r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
wall=time.monotonic()-t0; cpu=(int(st('cpu.stat')['usage_usec'])-c0)/1e6; stop[0]=1; t.join()
o=dict(label=label,rc=r.returncode,wall=round(wall,4),cpu=round(cpu,3),anon_before_MiB=round(base/2**20,1),anon_peak_MiB=round(peak[0]/2**20,1),load=open('/proc/loadavg').read().split()[0],out=[l[:300] for l in r.stdout.splitlines() if l.startswith('ftlc: ') or 'error' in l][-9:])
open(out,'a').write(json.dumps(o)+'\n'); print(json.dumps(o))
