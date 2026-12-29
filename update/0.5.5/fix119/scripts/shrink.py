# shrink.py <program folder> <out folder> <compiler that is right> <compiler that is wrong>: removes files and lines while g++ -pedantic-errors accepts, the first compiler agrees with g++ and the second does not ("-" as first: only g++ is asked)
import sys,os,subprocess,tempfile,shutil
src,out,good,bad=sys.argv[1:5]; F={n:open(f'{src}/{n}').read().split('\n') for n in os.listdir(src) if n.endswith(('.h','.cpp','.c'))}
o=open(src+'/order').read(); sep='(' in o; order=o.split(' (')[0].split(); T=tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(out)))
env={**os.environ,'FTLC_NOCACHE':'1','FTLC_JOBS':'1'}
def run(c,files):
    x=T+'/x'
    if os.path.exists(x): os.remove(x)
    a=[c,'-w',*(['-pedantic-errors'] if c=='g++' else [])]
    if sep:
        for f in files:
            if subprocess.run([*a,'-c',f,'-o',f+'.o'],cwd=T,capture_output=True,env=env).returncode: return None
        r=subprocess.run([*a,*[f+'.o' for f in files],'-o','x'],cwd=T,capture_output=True,env=env)
    else: r=subprocess.run([*a,*files,'-o','x'],cwd=T,capture_output=True,env=env)
    if r.returncode: return None
    q=subprocess.run([x],capture_output=True); return q.stdout,q.returncode
def ok(F,order):
    for n in os.listdir(T): os.remove(f'{T}/{n}')
    for n,l in F.items(): open(f'{T}/{n}','w').write('\n'.join(l))
    b=run(bad,order)
    g=run('g++',order)
    return g is not None and b!=g and (good=='-' or run(good,order)==g)
assert ok(F,order),'does not reproduce'
if sep:
    sep=False
    if not ok(F,order): sep=True
ch=True
while ch:
    ch=False
    for f in list(order):
        G={n:l for n,l in F.items() if n!=f}; p=[x for x in order if x!=f]
        if p:
            nm=f.rsplit('.',1)[0]; H={n:[x for x in l if x.strip() not in(f'void {nm}();',f'{nm}();')] for n,l in G.items()}
            if ok(H,p): F,order,ch=H,p,True
    for n in list(F):
        for z in (4,3,2,1):
            i=0
            while i<len(F[n]):
                G=dict(F); G[n]=F[n][:i]+F[n][i+z:]
                if ok(G,order): F,ch=G,True
                else: i+=1
F={n:l for n,l in F.items() if any(x.strip() for x in l)}
shutil.rmtree(T); os.makedirs(out)
for n,l in F.items(): open(f'{out}/{n}','w').write('\n'.join(l)+'\n')
open(out+'/order','w').write(' '.join(order)+(' (each with -c, then linked)' if sep else '')+'\n')
print('########',os.path.basename(src),open(out+'/order').read().strip())
for n in sorted(F): print('==',n); print('\n'.join(x for x in F[n] if x.strip()))
