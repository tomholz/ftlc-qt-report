# gcc_same_files.py <outdir>: compile the same source files (see gcc_cost.py) with g++ 16.2.1 and the options of the GCC build folders, 24 jobs at once, objects to <outdir>.
# Nothing is written to the build folders. Prints wall time, job seconds, CPU seconds. Then counts the lines each compiler run reads (g++ -E). No linking.
import re,sys,os,subprocess,time,shlex,runpy,io,contextlib,concurrent.futures as cf
here=os.path.dirname(os.path.abspath(__file__)); out=os.path.abspath(sys.argv[1]); os.makedirs(out,exist_ok=True)
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path(here+'/gcc_cost.py')
Q,hit=g['Q'],g['hit']; cmds={}
for b in {j[4] for _,j in hit}:
    txt=open(Q+b+'/build.ninja').read().replace('$\n','')
    for m in re.finditer(r'^build ([^:\n]+\.o): (C|CXX)_COMPILER\S* (\S+)(.*?)(?=^build |\Z)',txt,re.M|re.S):
        v=dict(re.findall(r'^  (DEFINES|FLAGS|INCLUDES) = (.*)$',m[4],re.M))
        cmds[b,m[1]]=['gcc' if m[2]=='C' else 'g++']+shlex.split(' '.join(v.get(k,'') for k in('DEFINES','INCLUDES','FLAGS')).replace('$$','$').replace('$ ',' '))+[m[3]]
L=[]
for i,(f,j) in enumerate(hit):
    c=cmds[j[4],j[5]]; L.append((j[0],Q+j[4],c,f'{out}/{i}.o',f))
L.sort(key=lambda x:-x[0])
def one(x):
    t=time.time(); r=subprocess.run(x[2][:-1]+['-c',x[2][-1],'-o',x[3]],cwd=x[1],capture_output=True,text=True); return time.time()-t,r.returncode,x[4],r.stderr[:300]
def lines(x): 
    r=subprocess.run(x[2][:-1]+['-E','-P',x[2][-1]],cwd=x[1],capture_output=True); return r.stdout.count(b'\n')
t0=time.time(); u0=os.times()
with cf.ThreadPoolExecutor(24) as ex: R=list(ex.map(one,L))
u=os.times(); bad=[r for r in R if r[1]]
print(f'{len(R)} files, {len(bad)} failed, wall {time.time()-t0:.1f} s, job seconds {sum(r[0] for r in R):.1f}, CPU user {u[2]-u0[2]:.1f} s sys {u[3]-u0[3]:.1f} s, longest file {max(r[0] for r in R):.1f} s')
for r in bad[:5]: print(r[2:])
with cf.ThreadPoolExecutor(24) as ex: n=sum(ex.map(lines,L))
print(f'non-empty lines after preprocessing, all files together: {n}')
