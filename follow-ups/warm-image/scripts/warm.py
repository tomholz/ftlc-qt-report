#!/usr/bin/env python3
"""warm.py <name> <cmd.json> <step>...   Start a compile server, send it build requests, stop it. Hold the lock outside.
Environment: F compiler, E "VAR=x VAR=y" switches, CAP, J back-end threads, PIN cpus, TAIL colon list of sources that may change
 (after REMAP), REMAP "from=to[;from=to]" applied to the whole command, OUT folder.
step: name[:file=replacement[,file=replacement]][@VAR=x,VAR=y]  Copies the replacement over `file` first (files must be copies in our
 folder), asks for a build, waits for the reply. A step "!restore" puts the originals back.
Writes raw/<name>.log (compiler output) and raw/<name>.txt (results)."""
import json,sys,os,subprocess,time,shutil,hashlib,re,threading
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
name,cmdf,*steps=sys.argv[1:]; E=os.environ; F=os.path.abspath(E['F']); OUT=E.get('OUT',H+'/out'); os.makedirs(OUT,exist_ok=True)
d=json.load(open(cmdf)); c=d['cmd']
for r in filter(None,E.get('REMAP','').split(';')):
    a,b=r.split('='); c=[x.replace(a,b) for x in c]
i=next(i for i,x in enumerate(c) if '/build/ftlc' in x); c=c[i+1:]; c[c.index('-o')+1]=f'{OUT}/{name}-server'
LOG=f'{H}/raw/{name}.log'; TXT=open(f'{H}/raw/{name}.txt','w')
def say(*a): print(*a,flush=True); print(*a,file=TXT,flush=True)
fifo=f'{H}/work/fifo.{os.getpid()}'; rep=fifo+'.reply'
for f in (fifo,rep): os.mkfifo(f)
env={**os.environ,'FTLC_NOCACHE':'1','FTLC_MEMLOG':E.get('MEMLOG','1'),'FTLC_JOBS':E.get('J','6'),'FTLC_SERVE':fifo,'FTLC_TAIL':E['TAIL'],**dict(x.split('=',1) for x in E.get('E','').split())}
log=open(LOG,'w'); t0=time.time()
p=subprocess.Popen(['systemd-run','--user','--scope','-q','-p','MemoryMax='+E.get('CAP','12G'),'-p','MemorySwapMax=0','taskset','-c',E.get('PIN','0-7'),F,'--time',*c],cwd=d['cwd'],env=env,stdout=log,stderr=log)
def text(): return open(LOG,errors='replace').read()
peak0=0
def cg():
    try:
        g=open(f'/proc/{p.pid}/cgroup').read().strip().split('::')[1]
        return int(re.search(r'^anon (\d+)',open(f'/sys/fs/cgroup{g}/memory.stat').read(),re.M)[1])>>20, int(open(f'/sys/fs/cgroup{g}/memory.peak').read())>>20
    except (OSError,TypeError): return 0,0
saved={}
try:
    while 'SERVER 0: ready' not in text():
        if p.poll() is not None: say(f'server died after {time.time()-t0:.1f} s, exit {p.returncode}'); print(text()[-3000:]); sys.exit(1)
        time.sleep(.05); peak0=max(peak0,cg()[0])
    time.sleep(.3); a,k=cg(); say(f'{name}: server up in {time.time()-t0-.3:.2f} s; holds {a} MB, highest on the way {peak0} MB (cgroup peak {k} MB)')
    for st in steps:
        if st=='!restore':
            for t,b in saved.items(): open(t,'wb').write(b)
            continue
        st,_,xenv=st.partition('@'); nm,_,ed=st.partition(':')
        for e in filter(None,ed.split(',')):
            t,s=e.split('='); saved.setdefault(t,open(t,'rb').read()); shutil.copyfile(s,t)
        out=f'{OUT}/{name}-{nm}'; pos=len(text()); base=cg()[0]; t=time.time(); peak=0; ans=[]
        if os.path.exists(out): os.unlink(out)
        open(fifo,'w').write(f'{out} {rep} {xenv}\n')
        th=threading.Thread(target=lambda:ans.append(open(rep).read()),daemon=True); th.start()
        while th.is_alive():
            th.join(.02); peak=max(peak,cg()[0])
            if p.poll() is not None: break
        dt=time.time()-t
        say(f'  {nm}: {dt:.2f} s, status {ans[0].strip() if ans else "server gone"}, server {base} MB + child {peak-base} MB = {peak} MB, md5 {hashlib.md5(open(out,"rb").read()).hexdigest()[:12] if os.path.exists(out) else None}')
        time.sleep(.6)
        for l in text()[pos:].split('\n'):
            if re.match(r'(AT|MEM|SERVER|restart)',l) or 'error' in l or 'reused' in l or 'kept' in l or 'DIFFER' in l: print('     ',l[:200],file=TXT)
        TXT.flush()
        if p.poll() is not None: say('server gone'); print(text()[-2500:]); break
finally:
    if p.poll() is None:
        try: fd=os.open(fifo,os.O_WRONLY|os.O_NONBLOCK); os.write(fd,b'quit x\n'); os.close(fd); p.wait(20)
        except (OSError,subprocess.TimeoutExpired): subprocess.run(['pkill','-P',str(p.pid)]); p.terminate()
    for t,b in saved.items(): open(t,'wb').write(b)
    for f in (fifo,rep): os.unlink(f)
