# tests.py <acq_tests> <outdir>: the app's 189 test commands, 10 at once, isolated (iso.sh); prints the ones that fail
import subprocess,sys,os,concurrent.futures as cf
exe,out=map(os.path.abspath,sys.argv[1:3]); here=os.path.dirname(os.path.abspath(__file__)); os.makedirs(out,exist_ok=True)
L=[l.split() for l in open(here+'/tests.txt') if l.strip()]
def run(t):
    w=f'{out}/{t[0]}'; os.makedirs(w,exist_ok=True)
    r=subprocess.run([here+'/iso.sh',exe,w+'/home','60',*t[1:]],cwd=w,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    open(w+'/log','wb').write(r.stdout)
    tot=[x for x in r.stdout.decode(errors='replace').split('\n') if x.startswith('Totals')]
    return t[0],r.returncode,tot[-1] if tot else 'no totals'
with cf.ThreadPoolExecutor(10) as ex: R=list(ex.map(run,L))
bad=[r for r in R if r[1]]
p=sum(int(r[2].split()[1]) for r in R if r[2].startswith('Totals'))
print(f'{len(R)-len(bad)} of {len(R)} programs ok, {p} checks passed')
for r in bad: print(*r)
