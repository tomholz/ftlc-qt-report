# a.py <name> <compiler> <mode or -> <jobs> [objects dir name to reuse] (outside the box): one clean build of the application: objects step, then the main command
# env WEIGHTS=<phases file of an earlier build>: use its measured seconds to order the work; TESTS=1: the test runner instead of the application; NOLOCK is not offered on purpose
import json,os,re,subprocess,sys
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B=os.path.realpath(H+'/../../forkbuild'); A=B+'/agent'; O=B+'/batch/app'; os.makedirs(O,exist_ok=True)
name,F,mode,J=sys.argv[1:5]; reuse=sys.argv[5] if len(sys.argv)>5 else None; F=os.path.abspath(F); T='TESTS' in os.environ
C=os.environ.get('CMD') or A+('/tests-cmd-O3.json' if T else '/app-cmd-O3.json'); c=json.load(open(C)); open(f'{O}/{name}.sources','w').write('\n'.join(c['src']))
out=f'{O}/{name}'; D=f'{O}/{reuse}' if reuse else f'{O}/objs-{name}'
if os.path.exists(out+'.ftlc'): sys.exit(out+' exists: use a new name')
base=f'. {H}/scripts/app-env.sh; export RO="$RO {os.environ.get("RO2","")}"; '
def fk(n,cmd,cap,need):
    r=subprocess.run(['bash','-c',base+f'exec {H}/scripts/idle.sh python3 {H}/scripts/fk.py {n} "$@"','_',*cmd],env={**os.environ,'CAP':cap,'NEED':need},capture_output=True,text=True)
    print(r.stdout.strip()[:330],r.stderr[-300:],flush=True); return json.loads(r.stdout.strip().split('\n')[-1])
w0=0
if not reuse:
    if T: os.environ.setdefault('OBJECTS',A+'/objects-tests.json')
    o=fk(f'a-{name}-obj',['python3',B+'/batch/bin/app_objects.py',F,D,J],'12G','12000'); w0=o['wall']; print(open(f'{H}/raw/fk-a-{name}-obj.txt').read()[:600].strip())
opt=[]
if mode!='-':
    subprocess.check_call(['python3',H+'/scripts/groups.py',mode,out+'.batch',out+'.sources',os.environ.get('ALONE',r'/app/src/|/app/ftlc3/acquisition|/tests?/')]); opt=[f'--batch={out}.batch']
os.environ['CMD']=C
o=fk(f'a-{name}',['--bind',A+'/app/src','<qt>/app/src','python3',B+'/batch/bin/app_link.py',F,out,D,J,*opt],os.environ.get('MAXCAP','17500M'),os.environ.get('NEED','15000'))
t=open(f'{H}/raw/fk-a-{name}.txt',errors='replace').read(); print('\n'.join([l for l in t.split('\n') if 'compiled' in l]+[l[:400] for l in t.split('\n') if 'error' in l][:15]), t.count('error: '),'errors')
print(f"SUM {name}: rc {o['rc']} objects {w0} main {o['wall']} total {w0+o['wall']:.1f} cpu {o['cpu']} anon {o['anon_peak_GiB']} cg {o['memory_peak_GiB']}",flush=True)
