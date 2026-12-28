# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
# qtrevert.py core|widgets <compiler> <unit>[,<unit>..]|ALL [...]: take Qt changes back in a private copy of qtbase and compile.
# The copy is mounted over the real path in a private mount namespace, so the real tree is not touched.
import sys,os,json,subprocess,re,collections,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from units import U
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); Q=os.environ['QT_ROOT']; mode,cc=sys.argv[1],os.path.abspath(sys.argv[2])
allf=[os.path.relpath(os.path.join(d,f),H+'/work/qt/orig') for d,_,fs in os.walk(H+'/work/qt/orig') for f in fs]
def files(u): return [f for f in allf if any(f==p or (p.endswith('/') and f.startswith(p)) for p in U[u])]
T='p_variant'
for arg in sys.argv[3:]:
    us=[u for u in U] if arg=='ALL' else arg.split(',') if arg!='NONE' else []
    if arg.startswith('ALL-'): us=[u for u in U if u not in arg[4:].split(',')]
    fs=[f for u in us for f in files(u)]
    for f in fs: shutil.copyfile(f'{H}/work/qt/orig/{f}',f'{H}/work/qt/base/{f}')
    j=f'{H}/work/core/{T}.json' if mode=='core' else Q+'/scratch/cache/w6.json'
    d=json.load(open(j)); c=d['cmd']; o=f'{H}/work/qt/out.{mode}.{os.getpid()}'; c[c.index('-o')+1]=o
    c=[cc]+c[next(i for i,x in enumerate(c) if '/build/ftlc' in x)+1:]
    pre=''
    if mode=='widgets' and os.environ.get('OBJS'):  # the 144 precompiled files must be compiled again when a header of theirs changes
        j=f'{H}/work/qt/w6objs.json'; pre=f'python3 {H}/scripts/objs.py {cc} {H}/work/qt/objs {j}.new >&2 && '; w=json.load(open(Q+'/scratch/cache/w6.json')); k=-1
        m={}
        for x in w['cmd']:
            if x.endswith('.o'): k+=1; m[x]=f'{H}/work/qt/objs/{k}_{os.path.basename(x)}'
        c=[m.get(x,x) for x in c]
    r=subprocess.run(['systemd-run','--user','--scope','-q','-p','MemoryMax=8G','-p','MemorySwapMax=0','unshare','-rm','sh','-c',f'mount --bind {H}/work/qt/base {Q}/qtbase && {pre}exec "$@"','sh',*c],cwd=d['cwd'],capture_output=True,text=True,errors='replace',env={**os.environ,'FTLC_NOCACHE':'1','FTLC_JOBS':'6'})
    for f in fs: shutil.copyfile(f'{Q}/qtbase/{f}',f'{H}/work/qt/base/{f}')
    e=[re.sub(r'\x1b\[[0-9;]*m','',x).replace(Q+'/','') for x in r.stderr.split('\n') if 'error:' in x]
    res='FAILS' if r.returncode else 'compiles'
    if not r.returncode:
        env={**os.environ,'QT_QPA_PLATFORM':'offscreen'}
        try: x=subprocess.run([o],capture_output=True,timeout=20,env=env,cwd=H+'/work/qt'); out=x.stdout; rc=x.returncode
        except subprocess.TimeoutExpired: out=b'';rc='timeout'
        if mode=='core': res+=', output '+('same as g++' if out==subprocess.run([f'{Q}/scratch/coreref/{T}'],capture_output=True,cwd=H+'/work/qt').stdout else 'DIFFERS')
        else: res+=f', runs rc {rc}: {out[:80]}'
        os.remove(o)
    os.makedirs(H+'/raw/qtrevert',exist_ok=True); open(f'{H}/raw/qtrevert/{mode}-{re.sub("[^A-Za-z0-9_.-]","_",arg)[:80]}.txt','w').write(r.stderr)
    print(f'{arg[:90]} | {len(fs)} files | {res} | {len(e)} errors',flush=True)
    for x,n in collections.Counter(re.sub(r'^(\S*/)?([^/ ]+):(\d+):\d+: error:',r'\2:\3:',x)[:190] for x in e).most_common(int(os.environ.get('N','3'))): print('      ',n,x,flush=True)
