# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# offcost.py <cmd.json>: user instructions of each compiler of the series with every switch off, on one QtCore test
import json,sys,os,subprocess
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); d=json.load(open(sys.argv[1])); c=d['cmd']; i=next(i for i,x in enumerate(c) if '/build/ftlc' in x)
out='/dev/shm/offcost.out'; c[c.index('-o')+1]=out; perf=os.environ['QT_ROOT']+'/scratch/bc/profile/perf/usr/bin/perf'
for n in ['c-none']+sorted(x for x in os.listdir(P+'/work/cc') if x[0]=='q')+['c-all']+sorted(x for x in os.listdir(P+'/work/cc') if x[0]=='a'):
    r=subprocess.run(['taskset','-c','0-7',perf,'stat','-x,','-e','cpu_core/instructions/u',f'{P}/work/cc/{n}/build/ftlc',*c[i+1:]],cwd=d['cwd'],env={**os.environ,'FTLC_NOCACHE':'1','FTLC_JOBS':'4'},capture_output=True,text=True)
    print(n,round(int([l for l in r.stderr.split('\n') if 'instructions' in l][0].split(',')[0])/1e9,3),subprocess.run(['sha256sum',out],capture_output=True,text=True).stdout[:12],flush=True)
os.remove(out)
