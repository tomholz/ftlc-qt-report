# trim-commands.py <trimmed Qt folder> <out prefix>: the application's, tests' and objects' command files for a trimmed Qt:
# every path in build-ftlc24 moves to the trimmed folder, and Qt sources that the trimmed configure no longer compiles are dropped
import json,os,re,subprocess,sys
D=os.path.realpath(sys.argv[1]); P=sys.argv[2]; Q='<qt>/'; A=Q+'scratch/forkbuild/agent/'; old=Q+'build-ftlc24'
db=json.loads(subprocess.run(['ninja','-C',D,'-t','compdb'],capture_output=True,text=True).stdout); have={os.path.normpath(os.path.join(e['directory'],e['file'])) for e in db}
mv=lambda x: x.replace(old+'/',D+'/')
def inner(f): m=re.search(r'#include "(.*?)"\s*$',open(f).read()); return m[1]
W=os.path.dirname(P)+'/wrap'; os.makedirs(W,exist_ok=True); lines=lambda f: sum(1 for _ in open(f,'rb'))
def keep(f):
    real=inner(f) if '/wrap/' in f else f
    if real.startswith(old+'/'): return os.path.exists(mv(real))
    if real.startswith(Q+'qtbase/src/') and '/testlib/' not in real: return real in have
    return True
for n,on in (('app-cmd-O3','objects'),('tests-cmd-O3','objects-tests')):
    u=json.load(open(f'{A}{on}.json')); c=json.load(open(f'{A}{n}.json')); objs=[x for x in c['cmd'] if x.endswith('.o')]; assert len(objs)==len(u)
    drop={k for k,x in enumerate(u) if not keep(x['path'])}; lost={objs[k] for k in drop}; print(on,len(u),'dropped',[u[k]['path'].split('/')[-1] for k in sorted(drop)])
    for x in u: x['path']=mv(x['path']); x['incdir']=[mv(d) for d in x['incdir']]
    json.dump([x for k,x in enumerate(u) if k not in drop],open(f'{P}{on}.json','w'))
    s=set(c['src']); gone=[f for f in c['src'] if not keep(f)]; g=set(gone)
    new=[x if x.endswith('.o') else mv(x) for x in c['cmd'] if x not in g and x not in lost]; o=dict(cwd=D,base=c['base'],src=[mv(f) for f in c['src'] if f not in g],cmd=new)
    json.dump(o,open(f'{P}{n}.json','w')); print(n,len(s),'->',len(o['src']),'sources;',len(gone),'gone,',sum(map(lines,gone)),'of',sum(map(lines,s)),'lines')
    if n[0]=='a': open(P+'gone','w').write('\n'.join(sorted(gone)))
