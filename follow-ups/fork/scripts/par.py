# par.py <name> <compiler row> <widgets|app> <syntax|S> <K> <P> : run the build as separate processes and measure it.
#   K=0: one process per source file and per .o (what `--separate` does); K>0: K groups of consecutive files, balanced by raw/weights-<w>.json
#   P: how many processes run at once; back-end threads per process = 24/P (K groups) or 1 (per file)
#   syntax: -fsyntax-only (per file only: ftlc checks each file of such a command on its own). S: front end + code generation, through -S
#   with a stand-in objdump; main.cpp is always its own process, because with main in the command only what main reaches is a root.
# Everything runs in one cgroup: 24 CPUs, cap CAP (default 12G) on the sum, no swap, no ftlc cache. Result: raw/<name>.json
import json,os,re,subprocess,sys,time,threading
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); Q=H+'/../..'
name,row,w,mode,K,P=sys.argv[1:7]; K=int(K); P=int(P)
if 'INNER' not in os.environ:
    os.environ['INNER']='1'
    sys.exit(subprocess.call(['systemd-run','--user','--scope','-q','-p','MemoryMax='+os.environ.get('CAP','12G'),'-p','MemorySwapMax=0','taskset','-c','0-23','python3',*sys.argv]))
if row=='rel': F,env0='<qt>/ftlc-0.5.0/ftlc',''
else: F,env0=subprocess.run(['bash','-c',f'. {Q}/report/v050all/scripts/sw.sh; row {row.removesuffix("-nm")}; echo "$F"; echo "$E"'],capture_output=True,text=True).stdout.strip().split('\n')
if row.endswith('-nm'): env0=env0.replace('FTLC_HDRMEMO=1','')   # -nm: the same switches without the header memo
d=json.load(open(Q+('/cache/w6.json' if w=='widgets' else '/app-cmd.json'))); c=d['cmd'][1:]; c=c[:c.index('-o')]
src=set(d['src']); flags=[a for a in c if a not in src and not a.endswith('.o')]
items=[a for a in c if a in src or a.endswith('.o')]; main=[a for a in items if a.endswith('/main.cpp')][:1]
if mode=='syntax': items=[a for a in items if not a.endswith('.o')]
only=os.environ.get('ONLY')
if only: items=[a for a in items if any(s in a for s in only.split(','))]
if os.environ.get('ONLYFILE'): L=set(open(os.environ['ONLYFILE']).read().split('\n')); items=[a for a in items if a in L]   # a rebuild: only these files
if K==0: groups=[[a] for a in items]
else:
    W=json.load(open(f'{H}/raw/weights-{w}.json')); rest=[a for a in items if a not in main]; tot=sum(W.get(a,.2) for a in rest)
    groups=[[] for _ in range(K)]; acc=0
    for a in rest: groups[min(K-1,int(acc/tot*K))].append(a); acc+=W.get(a,.2)
    groups+= [main]
if K==0 and os.path.exists(f'{H}/raw/weights-{w}.json'):   # heaviest first, so that the end of the run is not one long file
    W=json.load(open(f'{H}/raw/weights-{w}.json')); groups.sort(key=lambda g:-W.get(g[0],.2))
J=int(os.environ.get('JOBS') or (max(1,24//P) if K else 1))   # JOBS: back-end threads per process
env={**os.environ,'FTLC_NOCACHE':'1','FTLC_MEMLOG':'1','FTLC_JOBS':str(J),'PATH':H+'/fakebin:'+os.environ['PATH'],'TMPDIR':'/dev/shm',**dict(x.split('=',1) for x in env0.split())}
cg='/sys/fs/cgroup'+open('/proc/self/cgroup').read().split('::')[1].strip()
peak=[0]; stop=[False]
def watch():
    while not stop[0]:
        m=dict(l.split() for l in open(cg+'/memory.stat')); a=int(m['anon'])+int(m['kernel']); peak[0]=max(peak[0],a); time.sleep(.03)
t=threading.Thread(target=watch,daemon=True); t.start()
os.makedirs(H+'/work/'+name,exist_ok=True); sz=f'{H}/work/{name}/sizes'; open(sz,'w').close(); env['SIZES']=sz
marks={}; keep=[]  # keep: or subprocess reaps the children itself
def pump(i,f,log,s):   # keep the output and note when each FTLC_MEMLOG line arrives: the end of a phase
    for l in iter(f.readline,b''):
        log.write(l)
        if l.startswith(b'MEM '): marks.setdefault(i,{})[b' '.join(l.split()[1:-2]).decode().rstrip(':')]=time.monotonic()-s
    log.close()
run={}; res=[]; q=list(enumerate(groups)); load0=os.getloadavg()[0]; t0=time.monotonic()
while q or run:
    while q and len(run)<P:
        i,g=q.pop(0); log=open(f'{H}/work/{name}/{i}.log','wb'); s=time.monotonic()
        m=['-fsyntax-only'] if mode=='syntax' else ['-S','-o','/dev/null']
        if os.environ.get('DEPS'): m+=['-MD','-MF',f'{H}/work/{name}/{i}.d']
        p=subprocess.Popen([F,*flags,*m,*g],cwd=d['cwd'],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT); th=threading.Thread(target=pump,args=(i,p.stdout,log,s)); th.start()
        run[p.pid]=(i,g,s,th); keep.append(p)
    pid,st,ru=os.wait4(-1,0)
    if pid not in run: continue
    i,g,s,th=run.pop(pid); e=time.monotonic(); th.join(); txt=open(f'{H}/work/{name}/{i}.log',errors='replace').read()
    ph=marks.get(i,{})
    res.append(dict(i=i,n=len(g),first=g[0],rc=os.waitstatus_to_exitcode(st),wall=e-s,end=e-t0,cpu=ru.ru_utime+ru.ru_stime,rss=ru.ru_maxrss/1048576,ph=ph,err=[l[:300] for l in txt.split('\n') if 'error' in l][:3]))
wall=time.monotonic()-t0; stop[0]=True; t.join()
o=dict(name=name,row=row,compiler=F,switches=env0,workload=w,mode=mode,K=K,P=P,J=J,wall=wall,cpu=sum(r['cpu'] for r in res),fail=sum(r['rc']!=0 for r in res),procs=len(res),
  peak_sum_GiB=peak[0]/2**30,sum_rss_GiB=sum(r['rss'] for r in res),max_rss_GiB=max(r['rss'] for r in res),longest=max(r['wall'] for r in res),load_before=load0,oom=open(cg+'/memory.events').read().split(),res=res)
o['frontend_done']=max((r['end']-r['wall']+r['ph'].get('parsed',0) for r in res),default=0)
o['sum_frontend_wall']=sum(r['ph'].get('parsed',0) for r in res); o['sum_after_frontend_wall']=sum(r['wall']-r['ph'].get('parsed',r['wall']) for r in res)
o['written_MB']=sum(int(x) for x in open(sz).read().split())/1e6
json.dump(o,open(f'{H}/raw/{name}.json','w'),indent=0)
print(json.dumps({k:(round(v,2) if isinstance(v,float) else v) for k,v in o.items() if k not in('res','switches','compiler')}))
